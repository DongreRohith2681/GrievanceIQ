from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.user import User
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin/dashboard", tags=["Admin Dashboard"])


@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    counts = dict(db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all())
    return {
        "total_complaints": sum(counts.values()),
        "pending_complaints": counts.get("Pending", 0) + counts.get("Submitted", 0) + counts.get("Under Review", 0),
        "in_progress_complaints": counts.get("In Progress", 0),
        "resolved_complaints": counts.get("Resolved", 0),
        "rejected_complaints": counts.get("Rejected", 0),
        "total_citizens": db.query(func.count(User.id)).filter(User.role == "citizen").scalar() or 0,
        "total_officers": db.query(func.count(User.id)).filter(User.role == "officer").scalar() or 0,
    }


@router.get("/recent-complaints")
def recent_complaints(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    rows = db.query(Complaint, User.full_name).join(User, Complaint.user_id == User.id).order_by(Complaint.created_at.desc()).limit(5).all()
    return [{
        "complaint_id": complaint.complaint_id,
        "title": complaint.title,
        "category": complaint.category,
        "citizen_name": citizen_name,
        "status": complaint.status,
        "created_at": complaint.created_at,
    } for complaint, citizen_name in rows]


@router.get("/status-distribution")
def status_distribution(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    return [{"status": status_name, "count": count} for status_name, count in db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()]


@router.get("/category-distribution")
def category_distribution(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    return [{"category": category, "count": count} for category, count in db.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).order_by(func.count(Complaint.id).desc()).all()]


@router.get("/monthly-trends")
def monthly_trends(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    now = datetime.now(timezone.utc)
    current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    months = []
    year, month = current_month.year, current_month.month
    for offset in range(5, -1, -1):
        month_number = month - offset
        target_year = year + (month_number - 1) // 12
        target_month = (month_number - 1) % 12 + 1
        months.append(datetime(target_year, target_month, 1, tzinfo=timezone.utc))
    start = months[0]
    rows = db.query(func.date_trunc("month", Complaint.created_at), func.count(Complaint.id)).filter(Complaint.created_at >= start).group_by(func.date_trunc("month", Complaint.created_at)).all()
    values = {key.replace(tzinfo=timezone.utc) if key.tzinfo is None else key: count for key, count in rows}
    return [{"month": item.strftime("%Y-%m"), "count": values.get(item, 0)} for item in months]
