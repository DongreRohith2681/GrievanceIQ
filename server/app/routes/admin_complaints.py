from datetime import date, datetime, time

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.assignment_history import ComplaintAssignmentHistory
from app.schemas.status_schema import StatusUpdate
from app.schemas.assignment_schema import AssignmentUpdate
from app.schemas.department_schema import DepartmentUpdate
from app.schemas.priority_schema import PriorityUpdate
from app.services.workflow_service import CATEGORY_DEPT_MAP
from app.services.activity_service import record_activity
from app.models.user import User
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin/complaints", tags=["Admin Complaints"])


def complaint_payload(complaint: Complaint, citizen: User) -> dict:
    return {
        "complaint_id": complaint.complaint_id,
        "title": complaint.title,
        "description": complaint.description,
        "category": complaint.category,
        "priority": complaint.priority or "Normal",
        "status": complaint.status,
        "location": complaint.location,
        "department_id": complaint.department_id,
        "department_name": complaint.assigned_department or CATEGORY_DEPT_MAP.get(complaint.category, "General Municipal Services"),
        "image_url": complaint.image_url,
        "created_at": complaint.created_at,
        "updated_at": complaint.updated_at,
        "citizen": {"id": citizen.id, "full_name": citizen.full_name, "email": citizen.email, "phone": citizen.phone},
    }


@router.get("")
def list_admin_complaints(
    search: str | None = None,
    status: str | None = None,
    category: str | None = None,
    submitted_from: date | None = None,
    submitted_to: date | None = None,
    sort: str = Query("newest", pattern="^(newest|oldest)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    query = db.query(Complaint, User).join(User, Complaint.user_id == User.id)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Complaint.complaint_id.ilike(term), Complaint.title.ilike(term), User.full_name.ilike(term), User.email.ilike(term)))
    if status:
        query = query.filter(Complaint.status == status)
    if category:
        query = query.filter(Complaint.category == category)
    if submitted_from:
        query = query.filter(Complaint.created_at >= submitted_from)
    if submitted_to:
        query = query.filter(Complaint.created_at < datetime.combine(submitted_to, time.max))
    query = query.order_by(Complaint.created_at.desc() if sort == "newest" else Complaint.created_at.asc())
    total = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [complaint_payload(complaint, citizen) for complaint, citizen in rows], "total": total, "page": page, "page_size": page_size, "pages": (total + page_size - 1) // page_size}


@router.get("/{complaint_id}")
def get_admin_complaint(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    row = db.query(Complaint, User).join(User, Complaint.user_id == User.id).filter(Complaint.complaint_id == complaint_id).first()
    if row is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    return complaint_payload(*row)


@router.patch("/{complaint_id}/assignment")
def assign_complaint(complaint_id: str, payload: AssignmentUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    previous_officer_id = complaint.department_id
    if payload.officer_id is not None:
        officer = db.query(User).filter(User.id == payload.officer_id, User.role == "officer", User.is_active.is_(True)).first()
        if officer is None:
            from fastapi import HTTPException, status
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Active officer not found")
    if previous_officer_id != payload.officer_id:
        db.add(ComplaintAssignmentHistory(complaint_id=complaint.id, previous_officer_id=previous_officer_id, new_officer_id=payload.officer_id, department_id=payload.officer_id, assigned_by=_admin.id))
        officer_name = officer.full_name if payload.officer_id and officer else "Unassigned"
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="OFFICER_ASSIGNED",
            description=f"Complaint assigned to officer: {officer_name}." if payload.officer_id else "Complaint unassigned from officer.",
            previous_value=str(previous_officer_id) if previous_officer_id else None,
            new_value=str(payload.officer_id) if payload.officer_id else None,
            user=_admin
        )
    complaint.department_id = payload.officer_id
    db.commit()
    db.refresh(complaint)
    return {"complaint_id": complaint.complaint_id, "officer_id": complaint.department_id}


@router.patch("/{complaint_id}/status")
def update_status(complaint_id: str, payload: StatusUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    allowed_transitions = {
        "Submitted": {"Assigned", "Under Review", "In Progress", "Rejected"},
        "Assigned": {"In Progress", "Rejected"},
        "Under Review": {"Assigned", "In Progress", "Rejected"},
        "In Progress": {"Resolved", "Rejected"},
        "Resolved": set(),
        "Rejected": set(),
    }
    if complaint.status == payload.status:
        return {"message": "Status unchanged", "status": complaint.status}
    if payload.status not in allowed_transitions.get(complaint.status, set()):
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Cannot change status from {complaint.status} to {payload.status}")
    if payload.status == "Rejected" and not payload.remarks:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A rejection reason is required")
    if payload.status == "Resolved" and not payload.remarks:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Resolution notes are required")
    history = ComplaintStatusHistory(complaint_id=complaint.id, previous_status=complaint.status, new_status=payload.status, updated_by=admin.id, remarks=payload.remarks)
    prev_status = complaint.status
    complaint.status = payload.status
    db.add(history)
    
    act_type = "STATUS_CHANGED"
    if payload.status == "Resolved":
        act_type = "COMPLAINT_RESOLVED"
    elif payload.status == "Closed":
        act_type = "COMPLAINT_CLOSED"
        
    status_desc = f"Complaint status updated from '{prev_status}' to '{payload.status}'."
    if payload.remarks:
        status_desc += f" Remarks: {payload.remarks}"
        
    record_activity(
        db=db,
        complaint_id=complaint.id,
        activity_type=act_type,
        description=status_desc,
        previous_value=prev_status,
        new_value=payload.status,
        user=admin
    )
    try:
        db.commit()
        db.refresh(complaint)
    except Exception:
        db.rollback()
        raise
    return {"message": "Status updated", "status": complaint.status}


@router.get("/{complaint_id}/assignment-history")
def assignment_history(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    rows = db.query(ComplaintAssignmentHistory).filter(ComplaintAssignmentHistory.complaint_id == complaint.id).order_by(ComplaintAssignmentHistory.created_at.desc()).all()
    return [{"previous_officer_id": item.previous_officer_id, "new_officer_id": item.new_officer_id, "assigned_by": item.assigned_by, "created_at": item.created_at} for item in rows]


@router.get("/{complaint_id}/history")
def get_history(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    rows = db.query(ComplaintStatusHistory, User.full_name).join(User, ComplaintStatusHistory.updated_by == User.id).filter(ComplaintStatusHistory.complaint_id == complaint.id).order_by(ComplaintStatusHistory.created_at.desc()).all()
    return [{"previous_status": item.previous_status, "new_status": item.new_status, "updated_by": name, "remarks": item.remarks, "created_at": item.created_at} for item, name in rows]


@router.patch("/{complaint_id}/priority")
def update_priority(complaint_id: str, payload: PriorityUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    
    prev_priority = complaint.priority
    if prev_priority != payload.priority:
        complaint.priority = payload.priority
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="PRIORITY_CHANGED",
            description=f"Priority changed from '{prev_priority}' to '{payload.priority}'.",
            previous_value=prev_priority,
            new_value=payload.priority,
            user=_admin
        )
        db.commit()
        db.refresh(complaint)
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    return complaint_payload(complaint, citizen)


@router.patch("/{complaint_id}/department")
def update_department(complaint_id: str, payload: DepartmentUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    
    valid_departments = set(CATEGORY_DEPT_MAP.values())
    if payload.department_name not in valid_departments:
        from fastapi import HTTPException, status
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Invalid department name. Valid departments: {list(valid_departments)}")
    
    old_dept = complaint.assigned_department or CATEGORY_DEPT_MAP.get(complaint.category, "General Municipal Services")
    new_dept = payload.department_name
    
    if old_dept != new_dept:
        complaint.assigned_department = new_dept
        # If complaint was assigned to an officer, clearing officer assignment on department change for review safety
        if complaint.department_id is not None:
            db.add(ComplaintAssignmentHistory(complaint_id=complaint.id, previous_officer_id=complaint.department_id, new_officer_id=None, department_id=None, assigned_by=admin.id))
            record_activity(
                db=db,
                complaint_id=complaint.id,
                activity_type="OFFICER_ASSIGNED",
                description="Officer unassigned due to department reassignment review.",
                previous_value=str(complaint.department_id),
                new_value=None,
                user=admin
            )
            complaint.department_id = None
        
        # Record status/history note if remarks provided
        history_remarks = f"Department changed from '{old_dept}' to '{new_dept}'."
        if payload.remarks:
            history_remarks += f" Remarks: {payload.remarks}"
        
        db.add(ComplaintStatusHistory(
            complaint_id=complaint.id,
            previous_status=complaint.status,
            new_status=complaint.status,
            updated_by=admin.id,
            remarks=history_remarks
        ))
        
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="DEPARTMENT_CHANGED",
            description=history_remarks,
            previous_value=old_dept,
            new_value=new_dept,
            user=admin
        )
    
    db.commit()
    db.refresh(complaint)
        
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    return complaint_payload(complaint, citizen)
