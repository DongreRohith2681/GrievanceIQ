from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.user import User
from app.services.workflow_service import CATEGORY_DEPT_MAP
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin/analytics", tags=["Admin Analytics"])

@router.get("/summary")
def get_analytics_summary(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    status_counts = dict(db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all())
    priority_counts = dict(db.query(Complaint.priority, func.count(Complaint.id)).group_by(Complaint.priority).all())
    
    total = sum(status_counts.values())
    pending = status_counts.get("Pending", 0) + status_counts.get("Submitted", 0) + status_counts.get("Under Review", 0)
    assigned = status_counts.get("Assigned", 0)
    in_progress = status_counts.get("In Progress", 0)
    resolved = status_counts.get("Resolved", 0)
    closed = status_counts.get("Closed", 0)
    
    high_priority = priority_counts.get("High", 0)
    critical_priority = priority_counts.get("Critical", 0)
    
    return {
        "total_complaints": total,
        "pending_complaints": pending,
        "assigned_complaints": assigned,
        "in_progress_complaints": in_progress,
        "resolved_complaints": resolved,
        "closed_complaints": closed,
        "high_priority_complaints": high_priority,
        "critical_priority_complaints": critical_priority
    }

@router.get("/status-distribution")
def get_status_distribution(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    rows = db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all()
    return [{"status": status_name, "count": count} for status_name, count in rows]

@router.get("/department-distribution")
def get_department_distribution(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaints = db.query(Complaint.category, Complaint.assigned_department, Complaint.status).all()
    dept_map = {}
    for cat, assigned_dept, status_name in complaints:
        dept = assigned_dept or CATEGORY_DEPT_MAP.get(cat, "General Municipal Services")
        if dept not in dept_map:
            dept_map[dept] = {"department": dept, "total": 0, "pending": 0, "in_progress": 0, "resolved": 0}
        dept_map[dept]["total"] += 1
        if status_name in ["Submitted", "Pending", "Under Review", "Assigned"]:
            dept_map[dept]["pending"] += 1
        elif status_name == "In Progress":
            dept_map[dept]["in_progress"] += 1
        elif status_name in ["Resolved", "Closed"]:
            dept_map[dept]["resolved"] += 1
            
    return list(dept_map.values())

@router.get("/category-distribution")
def get_category_distribution(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    rows = db.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).order_by(func.count(Complaint.id).desc()).all()
    return [{"category": cat, "count": count} for cat, count in rows]

@router.get("/monthly-trends")
def get_monthly_trends(
    months_count: int = Query(default=6, ge=1, le=24),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin)
):
    now = datetime.now(timezone.utc)
    current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    month_list = []
    year, month = current_month.year, current_month.month
    for offset in range(months_count - 1, -1, -1):
        m_num = month - offset
        t_year = year + (m_num - 1) // 12
        t_month = (m_num - 1) % 12 + 1
        month_list.append(datetime(t_year, t_month, 1, tzinfo=timezone.utc))
        
    start_date = month_list[0]
    
    # Submissions by month
    submitted_rows = (
        db.query(func.date_trunc("month", Complaint.created_at), func.count(Complaint.id))
        .filter(Complaint.created_at >= start_date)
        .group_by(func.date_trunc("month", Complaint.created_at))
        .all()
    )
    submitted_dict = {
        (d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d): cnt for d, cnt in submitted_rows
    }
    
    # Resolutions by month (from status history or updated_at where resolved)
    resolved_rows = (
        db.query(func.date_trunc("month", ComplaintStatusHistory.created_at), func.count(ComplaintStatusHistory.id))
        .filter(ComplaintStatusHistory.new_status == "Resolved", ComplaintStatusHistory.created_at >= start_date)
        .group_by(func.date_trunc("month", ComplaintStatusHistory.created_at))
        .all()
    )
    resolved_dict = {
        (d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d): cnt for d, cnt in resolved_rows
    }
    
    result = []
    for m in month_list:
        result.append({
            "month": m.strftime("%Y-%m"),
            "submitted": submitted_dict.get(m, 0),
            "resolved": resolved_dict.get(m, 0)
        })
    return result

@router.get("/resolution-performance")
def get_resolution_performance(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    total = db.query(func.count(Complaint.id)).scalar() or 0
    resolved = db.query(func.count(Complaint.id)).filter(Complaint.status.in_(["Resolved", "Closed"])).scalar() or 0
    percentage = round((resolved / total * 100), 1) if total > 0 else 0.0
    
    # Calculate resolution time using status history for exact resolution timestamp
    res_times = []
    histories = (
        db.query(Complaint.created_at, ComplaintStatusHistory.created_at)
        .join(ComplaintStatusHistory, Complaint.id == ComplaintStatusHistory.complaint_id)
        .filter(ComplaintStatusHistory.new_status == "Resolved")
        .all()
    )
    
    for created, res_time in histories:
        diff_hours = (res_time - created).total_seconds() / 3600.0
        if diff_hours >= 0:
            res_times.append(diff_hours)
            
    avg_hours = round(sum(res_times) / len(res_times), 1) if res_times else 0.0
    fastest_hours = round(min(res_times), 1) if res_times else 0.0
    
    # Overdue count (e.g., in progress or submitted > 72 hours without resolution)
    now = datetime.now(timezone.utc)
    open_complaints = db.query(Complaint.created_at).filter(Complaint.status.notin_(["Resolved", "Closed", "Rejected"])).all()
    overdue_count = sum(1 for (c_time,) in open_complaints if (now - c_time).total_seconds() > (72 * 3600))
    
    return {
        "resolution_percentage": percentage,
        "average_resolution_hours": avg_hours,
        "fastest_resolution_hours": fastest_hours,
        "overdue_complaints": overdue_count,
        "total_resolved": resolved,
        "total_complaints": total
    }

@router.get("/officer-performance")
def get_officer_performance(db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    officers = db.query(User).filter(User.role == "officer", User.is_active.is_(True)).all()
    officer_stats = []
    
    for off in officers:
        assigned = db.query(func.count(Complaint.id)).filter(Complaint.department_id == off.id).scalar() or 0
        resolved = db.query(func.count(Complaint.id)).filter(Complaint.department_id == off.id, Complaint.status.in_(["Resolved", "Closed"])).scalar() or 0
        in_progress = db.query(func.count(Complaint.id)).filter(Complaint.department_id == off.id, Complaint.status == "In Progress").scalar() or 0
        pending = db.query(func.count(Complaint.id)).filter(Complaint.department_id == off.id, Complaint.status.in_(["Submitted", "Pending", "Under Review", "Assigned"])).scalar() or 0
        
        # Calculate officer average resolution hours
        histories = (
            db.query(Complaint.created_at, ComplaintStatusHistory.created_at)
            .join(ComplaintStatusHistory, Complaint.id == ComplaintStatusHistory.complaint_id)
            .filter(Complaint.department_id == off.id, ComplaintStatusHistory.new_status == "Resolved")
            .all()
        )
        diffs = [(r - c).total_seconds() / 3600.0 for c, r in histories if (r - c).total_seconds() >= 0]
        avg_res = round(sum(diffs) / len(diffs), 1) if diffs else 0.0
        
        officer_stats.append({
            "officer_id": off.id,
            "officer_name": off.full_name,
            "officer_email": off.email,
            "assigned_complaints": assigned,
            "resolved_complaints": resolved,
            "in_progress_complaints": in_progress,
            "pending_complaints": pending,
            "average_resolution_hours": avg_res
        })
        
    return officer_stats
