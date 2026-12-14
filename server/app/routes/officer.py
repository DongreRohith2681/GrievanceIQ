from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.user import User
from app.utils.dependencies import require_officer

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
