from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.user import User
from app.utils.dependencies import require_admin
from app.services.workflow_service import CATEGORY_DEPT_MAP

router = APIRouter(prefix="/admin/officer-performance", tags=["Officer Performance"])


def get_officer_stats_query(db: Session, officer_id: int):
    complaints = db.query(Complaint).filter(Complaint.department_id == officer_id).all()
    total_assigned = len(complaints)
    pending = sum(1 for c in complaints if c.status in ("Submitted", "Pending", "Under Review", "Assigned"))
    in_progress = sum(1 for c in complaints if c.status == "In Progress")
    resolved = sum(1 for c in complaints if c.status in ("Resolved", "Closed"))
    overdue = sum(1 for c in complaints if c.is_overdue)

    # Calculate average resolution time for resolved complaints
    res_times = []
    for c in complaints:
        if c.status in ("Resolved", "Closed"):
            # find resolution timestamp from history
            hist = (
                db.query(ComplaintStatusHistory)
                .filter(ComplaintStatusHistory.complaint_id == c.id, ComplaintStatusHistory.new_status == "Resolved")
                .order_by(ComplaintStatusHistory.created_at.desc())
                .first()
            )
            resolved_at = hist.created_at if hist else c.updated_at
            if resolved_at and c.created_at:
                start = c.created_at if c.created_at.tzinfo else c.created_at.replace(tzinfo=timezone.utc)
                end = resolved_at if resolved_at.tzinfo else resolved_at.replace(tzinfo=timezone.utc)
                diff_hours = (end - start).total_seconds() / 3600.0
                if diff_hours >= 0:
                    res_times.append(diff_hours)

    avg_res_hours = round(sum(res_times) / len(res_times), 1) if res_times else 0.0

    return {
        "total_assigned": total_assigned,
        "pending": pending,
        "in_progress": in_progress,
        "resolved": resolved,
        "overdue": overdue,
        "avg_resolution_hours": avg_res_hours,
    }


@router.get("/summary")
def officer_performance_summary(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    officers = db.query(User).filter(User.role == "officer").all()
    total_officers = len(officers)
    active_officers = sum(1 for o in officers if o.is_active)

    all_assigned = db.query(Complaint).filter(Complaint.department_id.isnot(None)).all()
    total_assigned = len(all_assigned)
    total_resolved = sum(1 for c in all_assigned if c.status in ("Resolved", "Closed"))
    pending = sum(1 for c in all_assigned if c.status in ("Submitted", "Pending", "Under Review", "Assigned"))
    overdue = sum(1 for c in all_assigned if c.is_overdue)

    return {
        "total_officers": total_officers,
        "active_officers": active_officers,
        "total_assigned_complaints": total_assigned,
        "total_resolved_complaints": total_resolved,
        "pending_complaints": pending,
        "overdue_complaints": overdue,
    }


@router.get("")
def list_officer_performance(
    department: str | None = None,
    officer_id: int | None = None,
    status: str | None = None,
    priority: str | None = None,
    submitted_from: date | None = None,
    submitted_to: date | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    officer_query = db.query(User).filter(User.role == "officer")
    if officer_id:
        officer_query = officer_query.filter(User.id == officer_id)
    if search:
        term = f"%{search.strip()}%"
        officer_query = officer_query.filter(or_(User.full_name.ilike(term), User.email.ilike(term)))
    
    officers = officer_query.all()
    result_items = []

    for officer in officers:
        c_query = db.query(Complaint).filter(Complaint.department_id == officer.id)
        if status:
            c_query = c_query.filter(Complaint.status == status)
        if priority:
            c_query = c_query.filter(Complaint.priority == priority)
        if department:
            matching_cats = [cat for cat, dept in CATEGORY_DEPT_MAP.items() if dept.lower() == department.lower()]
            c_query = c_query.filter(
                or_(
                    Complaint.assigned_department.ilike(f"%{department}%"),
                    and_ if 'and_' in globals() else Complaint.category.in_(matching_cats),
                )
            )
        if submitted_from:
            c_query = c_query.filter(Complaint.created_at >= submitted_from)
        if submitted_to:
            c_query = c_query.filter(Complaint.created_at <= datetime.combine(submitted_to, datetime.max.time()).replace(tzinfo=timezone.utc))

        complaints = c_query.all()
        # If department filter was requested but didn't match via assigned_department, filter python-side accurately
        if department:
            complaints = [c for c in complaints if (c.assigned_department or CATEGORY_DEPT_MAP.get(c.category, "General Municipal Services")).lower() == department.lower()]

        total_assigned = len(complaints)
        pending = sum(1 for c in complaints if c.status in ("Submitted", "Pending", "Under Review", "Assigned"))
        in_progress = sum(1 for c in complaints if c.status == "In Progress")
        resolved = sum(1 for c in complaints if c.status in ("Resolved", "Closed"))
        overdue = sum(1 for c in complaints if c.is_overdue)

        res_times = []
        for c in complaints:
            if c.status in ("Resolved", "Closed"):
                hist = (
                    db.query(ComplaintStatusHistory)
                    .filter(ComplaintStatusHistory.complaint_id == c.id, ComplaintStatusHistory.new_status == "Resolved")
                    .order_by(ComplaintStatusHistory.created_at.desc())
                    .first()
                )
                resolved_at = hist.created_at if hist else c.updated_at
                if resolved_at and c.created_at:
                    start = c.created_at if c.created_at.tzinfo else c.created_at.replace(tzinfo=timezone.utc)
                    end = resolved_at if resolved_at.tzinfo else resolved_at.replace(tzinfo=timezone.utc)
                    diff_hours = (end - start).total_seconds() / 3600.0
                    if diff_hours >= 0:
                        res_times.append(diff_hours)

        avg_res_hours = round(sum(res_times) / len(res_times), 1) if res_times else 0.0

        result_items.append({
            "officer_id": officer.id,
            "officer_name": officer.full_name,
            "email": officer.email,
            "department": "General Municipal Services",  # or mapped department
            "total_assigned": total_assigned,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "overdue": overdue,
            "average_resolution_time_hours": avg_res_hours,
        })

    return result_items


@router.get("/workload")
def get_officer_workload(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    officers = db.query(User).filter(User.role == "officer", User.is_active.is_(True)).all()
    workload_list = []
    for officer in officers:
        stats = get_officer_stats_query(db, officer.id)
        workload_list.append({
            "officer_id": officer.id,
            "officer_name": officer.full_name,
            "email": officer.email,
            "active_workload": stats["pending"] + stats["in_progress"],
            "total_assigned": stats["total_assigned"],
            "resolved": stats["resolved"],
            "overdue": stats["overdue"],
            "avg_resolution_hours": stats["avg_resolution_hours"],
        })

    # Recommend officer with lowest active workload
    recommended = min(workload_list, key=lambda x: x["active_workload"]) if workload_list else None

    return {
        "officers": workload_list,
        "recommended_officer_id": recommended["officer_id"] if recommended else None,
    }


@router.get("/{officer_id}")
def get_officer_details(officer_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    officer = db.query(User).filter(User.id == officer_id, User.role == "officer").first()
    if not officer:
        raise HTTPException(status_code=404, detail="Officer not found")

    stats = get_officer_stats_query(db, officer.id)
    complaints = db.query(Complaint).filter(Complaint.department_id == officer.id).order_by(Complaint.created_at.desc()).all()

    complaint_items = []
    for c in complaints:
        complaint_items.append({
            "complaint_id": c.complaint_id,
            "title": c.title,
            "category": c.category,
            "priority": c.priority,
            "status": c.status,
            "department_name": c.department_name,
            "is_overdue": c.is_overdue,
            "created_at": c.created_at,
        })

    return {
        "officer": {
            "id": officer.id,
            "full_name": officer.full_name,
            "email": officer.email,
            "phone": officer.phone,
            "is_active": officer.is_active,
            "created_at": officer.created_at,
        },
        "stats": stats,
        "complaints": complaint_items,
    }
