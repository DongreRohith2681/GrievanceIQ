from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.user import User
from app.schemas.status_schema import OfficerStatusUpdate
from app.utils.dependencies import require_officer
from app.services.activity_service import record_activity

router = APIRouter(prefix="/officer", tags=["Officer"])


def assigned_query(db: Session, officer: User):
    return db.query(Complaint).filter(Complaint.department_id == officer.id)


def payload(item: Complaint) -> dict:
    return {
        "complaint_id": item.complaint_id,
        "title": item.title,
        "description": item.description,
        "category": item.category,
        "priority": item.priority,
        "status": item.status,
        "location": item.location,
        "department_id": item.department_id,
        "image_url": item.image_url,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
    }


@router.get("/dashboard/stats")
def stats(db: Session = Depends(get_db), officer: User = Depends(require_officer)):
    rows = assigned_query(db, officer).with_entities(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
    counts = dict(rows)
    return {
        "total_assigned": sum(counts.values()),
        "pending": counts.get("Submitted", 0) + counts.get("Pending", 0) + counts.get("Under Review", 0),
        "in_progress": counts.get("In Progress", 0),
        "resolved": counts.get("Resolved", 0),
    }


@router.get("/complaints")
def complaints(search: str | None = None, status: str | None = None, priority: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db), officer: User = Depends(require_officer)):
    query = assigned_query(db, officer)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Complaint.title.ilike(term), Complaint.complaint_id.ilike(term)))
    if status:
        query = query.filter(Complaint.status == status)
    if priority:
        query = query.filter(Complaint.priority == priority)
    total = query.count()
    items = query.order_by(Complaint.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [payload(item) for item in items], "total": total, "page": page, "page_size": page_size, "pages": (total + page_size - 1) // page_size}


@router.get("/complaints/{complaint_id}")
def complaint_detail(complaint_id: str, db: Session = Depends(get_db), officer: User = Depends(require_officer)):
    item = assigned_query(db, officer).filter(Complaint.complaint_id == complaint_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Assigned complaint not found")
    return payload(item)


@router.patch("/complaints/{complaint_id}/status")
def update_status(complaint_id: str, update: OfficerStatusUpdate, db: Session = Depends(get_db), officer: User = Depends(require_officer)):
    item = assigned_query(db, officer).filter(Complaint.complaint_id == complaint_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Assigned complaint not found")
    allowed_transitions = {
        "Submitted": {"Pending", "In Progress", "Rejected"},
        "Assigned": {"Pending", "In Progress", "Rejected"},
        "Pending": {"In Progress", "Rejected"},
        "In Progress": {"Resolved", "Rejected"},
        "Resolved": set(),
        "Rejected": set(),
    }
    if item.status == update.status and not update.remarks:
        return payload(item)
    if item.status != update.status and update.status not in allowed_transitions.get(item.status, set()):
        raise HTTPException(status_code=409, detail=f"Cannot change status from {item.status} to {update.status}")
    if update.status == "Rejected" and not update.remarks:
        raise HTTPException(status_code=422, detail="A rejection reason is required")
    if update.status == "Resolved" and not update.remarks:
        raise HTTPException(status_code=422, detail="Resolution notes are required")
    if item.status != update.status:
        db.add(ComplaintStatusHistory(complaint_id=item.id, previous_status=item.status, new_status=update.status, updated_by=officer.id, remarks=update.remarks))
        prev_st = item.status
        item.status = update.status
        
        act_type = "STATUS_CHANGED"
        if update.status == "Resolved":
            act_type = "COMPLAINT_RESOLVED"
            
        desc = f"Officer updated status from '{prev_st}' to '{update.status}'."
        if update.remarks:
            desc += f" Remarks: {update.remarks}"
            
        record_activity(
            db=db,
            complaint_id=item.id,
            activity_type=act_type,
            description=desc,
            previous_value=prev_st,
            new_value=update.status,
            user=officer
        )
    elif update.remarks:
        db.add(ComplaintStatusHistory(complaint_id=item.id, previous_status=item.status, new_status=item.status, updated_by=officer.id, remarks=update.remarks))
        record_activity(
            db=db,
            complaint_id=item.id,
            activity_type="STATUS_CHANGED",
            description=f"Officer progress update: {update.remarks}",
            previous_value=item.status,
            new_value=item.status,
            user=officer
        )
    try:
        db.commit()
        db.refresh(item)
    except Exception:
        db.rollback()
        raise
    return payload(item)


@router.get("/complaints/{complaint_id}/history")
def complaint_history(complaint_id: str, db: Session = Depends(get_db), officer: User = Depends(require_officer)):
    item = assigned_query(db, officer).filter(Complaint.complaint_id == complaint_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Assigned complaint not found")
    rows = db.query(ComplaintStatusHistory, User.full_name).join(User, ComplaintStatusHistory.updated_by == User.id).filter(ComplaintStatusHistory.complaint_id == item.id).order_by(ComplaintStatusHistory.created_at.asc()).all()
    return [{"previous_status": event.previous_status, "new_status": event.new_status, "updated_by": name, "remarks": event.remarks, "created_at": event.created_at} for event, name in rows]
