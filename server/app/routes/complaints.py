from datetime import datetime, timezone
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.user import User
from app.schemas.complaint_schema import (
    ComplaintCreate,
    ComplaintResponse,
    ComplaintUpdate,
    DuplicateCheckRequest,
    DuplicateComplaintItem,
    ReopenRequest,
)
from app.utils.dependencies import get_current_user
from app.services.activity_service import record_activity
from app.services.duplicate_service import find_similar_complaints

router = APIRouter(prefix="/complaints", tags=["Complaints"])


def find_complaint(complaint_id: str, db: Session) -> Complaint:
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return complaint


def ensure_access(complaint: Complaint, user: User) -> None:
    if user.role != "admin" and complaint.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot access this complaint")


def generate_reference(db: Session) -> str:
    for _ in range(5):
        reference = f"CF-{datetime.now(timezone.utc).year}-{secrets.token_hex(3).upper()}"
        if not db.query(Complaint).filter(Complaint.complaint_id == reference).first():
            return reference
    raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Could not generate complaint reference")


@router.post("/", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(payload: ComplaintCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = Complaint(complaint_id=generate_reference(db), user_id=user.id, **payload.model_dump())
    db.add(complaint)
    try:
        db.commit()
        db.refresh(complaint)
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="COMPLAINT_SUBMITTED",
            description=f"Complaint submitted by citizen under category '{complaint.category}' with priority '{complaint.priority}'.",
            new_value=complaint.status,
            user=user
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Complaint reference conflict") from exc
    return complaint


@router.get("/stats")
def complaint_stats(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    counts = db.query(Complaint.status, func.count(Complaint.id)).filter(Complaint.user_id == user.id).group_by(Complaint.status).all()
    values = {status_name: count for status_name, count in counts}
    return {
        "total_complaints": sum(values.values()),
        "pending_complaints": values.get("Pending", 0) + values.get("Submitted", 0),
        "in_progress_complaints": values.get("In Progress", 0),
        "resolved_complaints": values.get("Resolved", 0),
        "rejected_complaints": values.get("Rejected", 0),
    }


@router.get("/recent", response_model=list[ComplaintResponse])
def recent_complaints(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Complaint).filter(Complaint.user_id == user.id).order_by(Complaint.created_at.desc()).limit(5).all()


@router.get("/my", response_model=list[ComplaintResponse])
def my_complaints(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Complaint).filter(Complaint.user_id == user.id).order_by(Complaint.created_at.desc()).all()


@router.get("/", response_model=list[ComplaintResponse])
def list_complaints(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = db.query(Complaint)
    if user.role != "admin":
        query = query.filter(Complaint.user_id == user.id)
    return query.order_by(Complaint.created_at.desc()).all()


@router.get("/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    ensure_access(complaint, user)
    return complaint


@router.get("/{complaint_id}/assignment-history")
def citizen_assignment_history(complaint_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    ensure_access(complaint, user)
    from app.models.assignment_history import ComplaintAssignmentHistory
    rows = db.query(ComplaintAssignmentHistory).filter(ComplaintAssignmentHistory.complaint_id == complaint.id).order_by(ComplaintAssignmentHistory.created_at.asc()).all()
    return [{"previous_officer_id": row.previous_officer_id, "new_officer_id": row.new_officer_id, "assigned_by": row.assigned_by, "created_at": row.created_at} for row in rows]


@router.get("/{complaint_id}/history")
def complaint_history(complaint_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    ensure_access(complaint, user)
    rows = db.query(ComplaintStatusHistory, User.full_name).join(User, ComplaintStatusHistory.updated_by == User.id).filter(ComplaintStatusHistory.complaint_id == complaint.id).order_by(ComplaintStatusHistory.created_at.asc()).all()
    return [{"previous_status": item.previous_status, "new_status": item.new_status, "updated_by": name, "remarks": item.remarks, "created_at": item.created_at} for item, name in rows]


@router.get("/{complaint_id}/activities")
def get_complaint_activities(complaint_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    if user.role == "citizen" and complaint.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot access activities for this complaint")
    elif user.role == "officer" and complaint.department_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot access activities for this complaint")
    
    from app.models.complaint_activity import ComplaintActivity
    activities = (
        db.query(ComplaintActivity, User.full_name)
        .outerjoin(User, ComplaintActivity.performed_by_id == User.id)
        .filter(ComplaintActivity.complaint_id == complaint.id)
        .order_by(ComplaintActivity.created_at.asc())
        .all()
    )
    return [
        {
            "id": act.id,
            "activity_type": act.activity_type,
            "description": act.description,
            "previous_value": act.previous_value,
            "new_value": act.new_value,
            "performed_by_name": name or (act.performed_by_role.capitalize() if act.performed_by_role else "System"),
            "performed_by_role": act.performed_by_role or "System",
            "created_at": act.created_at,
        }
        for act, name in activities
    ]


@router.put("/{complaint_id}", response_model=ComplaintResponse)
def update_complaint(complaint_id: str, payload: ComplaintUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    ensure_access(complaint, user)
    changes = payload.model_dump(exclude_unset=True)
    if user.role != "admin":
        if complaint.status != "Submitted":
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This complaint can no longer be edited")
        if "status" in changes or "department_id" in changes:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrative fields require admin access")
    for key, value in changes.items():
        setattr(complaint, key, value)
    db.commit()
    db.refresh(complaint)
    return complaint


@router.post("/check-duplicates", response_model=list[DuplicateComplaintItem])
def check_duplicates(
    payload: DuplicateCheckRequest,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    """
    Search for similar civic complaints using text normalization, TF-IDF, and cosine similarity.
    Exposes only non-PII, public municipal fields (no citizen name, email, or private contact).
    """
    return find_similar_complaints(
        db=db,
        description=payload.description,
        title=payload.title,
        category=payload.category,
    )


@router.post("/{complaint_id}/reopen-request", response_model=ComplaintResponse)
def request_reopen(
    complaint_id: str,
    payload: ReopenRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    complaint = find_complaint(complaint_id, db)
    if user.role != "admin" and complaint.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You can only request reopening for your own complaints")

    if complaint.status not in ("Resolved", "Closed"):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot request reopening for complaint with status '{complaint.status}'. Only Resolved or Closed complaints can be reopened.",
        )

    if complaint.reopen_requested:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A reopening request is already pending review for this complaint.",
        )

    complaint.reopen_requested = True
    complaint.reopen_reason = payload.reason

    record_activity(
        db=db,
        complaint_id=complaint.id,
        activity_type="COMPLAINT_REOPEN_REQUESTED",
        description=f"Citizen requested complaint reopening. Reason: {payload.reason}",
        new_value="Reopen Requested",
        user=user,
    )
    db.commit()
    db.refresh(complaint)
    return complaint


@router.delete("/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_complaint(complaint_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    complaint = find_complaint(complaint_id, db)
    ensure_access(complaint, user)
    if user.role != "admin" and complaint.status != "Submitted":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="This complaint can no longer be deleted")
    db.delete(complaint)
    db.commit()
