from datetime import date, datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, and_, case, func
from sqlalchemy.orm import Session, aliased

from app.database import get_db
from app.models.complaint import Complaint
from app.models.complaint_history import ComplaintStatusHistory
from app.models.assignment_history import ComplaintAssignmentHistory
from app.schemas.status_schema import StatusUpdate
from app.schemas.assignment_schema import AssignmentUpdate
from app.schemas.department_schema import DepartmentUpdate
from app.schemas.priority_schema import PriorityUpdate
from app.schemas.complaint_schema import EscalateRequest, ReopenApproval
from app.services.workflow_service import CATEGORY_DEPT_MAP
from app.services.activity_service import record_activity
from app.models.user import User
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin/complaints", tags=["Admin Complaints"])


def complaint_payload(complaint: Complaint, citizen: User, officer: User | None = None) -> dict:
    dept_name = complaint.assigned_department or CATEGORY_DEPT_MAP.get(complaint.category, "General Municipal Services")
    return {
        "complaint_id": complaint.complaint_id,
        "title": complaint.title,
        "description": complaint.description,
        "category": complaint.category,
        "priority": complaint.priority or "Normal",
        "status": complaint.status,
        "location": complaint.location,
        "department_id": complaint.department_id,
        "department_name": dept_name,
        "is_escalated": complaint.is_escalated,
        "escalated_at": complaint.escalated_at,
        "escalation_reason": complaint.escalation_reason,
        "is_overdue": complaint.is_overdue,
        "reopen_requested": complaint.reopen_requested,
        "reopen_reason": complaint.reopen_reason,
        "image_url": complaint.image_url,
        "created_at": complaint.created_at,
        "updated_at": complaint.updated_at,
        "citizen": {
            "id": citizen.id,
            "full_name": citizen.full_name,
            "email": citizen.email,
            "phone": citizen.phone,
        } if citizen else None,
        "officer": {
            "id": officer.id,
            "full_name": officer.full_name,
            "email": officer.email,
        } if officer else None,
    }


@router.get("")
def list_admin_complaints(
    search: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    category: str | None = None,
    department: str | None = None,
    officer_id: int | None = None,
    submitted_from: date | None = None,
    submitted_to: date | None = None,
    resolved_from: date | None = None,
    resolved_to: date | None = None,
    is_overdue: bool | None = None,
    is_escalated: bool | None = None,
    reopen_requested: bool | None = None,
    sort: str = Query("newest", pattern="^(newest|oldest|priority|recently_updated|unresolved_first)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    citizen_alias = aliased(User)
    officer_alias = aliased(User)

    query = (
        db.query(Complaint, citizen_alias, officer_alias)
        .join(citizen_alias, Complaint.user_id == citizen_alias.id)
        .outerjoin(officer_alias, Complaint.department_id == officer_alias.id)
    )

    # 1. Advanced Search (Complaint ID, Description, Title, Category, Department, Citizen, Officer)
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Complaint.complaint_id.ilike(term),
                Complaint.title.ilike(term),
                Complaint.description.ilike(term),
                Complaint.category.ilike(term),
                Complaint.assigned_department.ilike(term),
                citizen_alias.full_name.ilike(term),
                citizen_alias.email.ilike(term),
                officer_alias.full_name.ilike(term),
                officer_alias.email.ilike(term),
            )
        )

    # 2. Advanced Simultaneous Filtering
    if status:
        query = query.filter(Complaint.status == status)

    if priority:
        query = query.filter(Complaint.priority == priority)

    if category:
        query = query.filter(Complaint.category == category)

    if department:
        matching_cats = [cat for cat, dept in CATEGORY_DEPT_MAP.items() if dept.lower() == department.lower()]
        query = query.filter(
            or_(
                Complaint.assigned_department.ilike(f"%{department}%"),
                and_(Complaint.assigned_department.is_(None), Complaint.category.in_(matching_cats)),
            )
        )

    if officer_id is not None:
        if officer_id == 0:
            query = query.filter(Complaint.department_id.is_(None))
        else:
            query = query.filter(Complaint.department_id == officer_id)

    if submitted_from:
        query = query.filter(Complaint.created_at >= submitted_from)

    if submitted_to:
        query = query.filter(Complaint.created_at <= datetime.combine(submitted_to, time.max))

    if resolved_from or resolved_to:
        res_subquery = db.query(ComplaintStatusHistory.complaint_id).filter(ComplaintStatusHistory.new_status == "Resolved")
        if resolved_from:
            res_subquery = res_subquery.filter(ComplaintStatusHistory.created_at >= resolved_from)
        if resolved_to:
            res_subquery = res_subquery.filter(ComplaintStatusHistory.created_at <= datetime.combine(resolved_to, time.max))
        query = query.filter(Complaint.id.in_(res_subquery))

    if is_escalated is not None:
        query = query.filter(Complaint.is_escalated == is_escalated)

    if reopen_requested is not None:
        query = query.filter(Complaint.reopen_requested == reopen_requested)

    if is_overdue is True:
        sla_case = case(
            (Complaint.priority == "Critical", 24 * 3600),
            (Complaint.priority == "High", 48 * 3600),
            (Complaint.priority == "Normal", 72 * 3600),
            (Complaint.priority == "Medium", 72 * 3600),
            (Complaint.priority == "Low", 120 * 3600),
            else_=72 * 3600,
        )
        query = query.filter(
            Complaint.status.notin_(["Resolved", "Closed", "Rejected"]),
            func.extract("epoch", func.now() - Complaint.created_at) > sla_case,
        )
    elif is_overdue is False:
        sla_case = case(
            (Complaint.priority == "Critical", 24 * 3600),
            (Complaint.priority == "High", 48 * 3600),
            (Complaint.priority == "Normal", 72 * 3600),
            (Complaint.priority == "Medium", 72 * 3600),
            (Complaint.priority == "Low", 120 * 3600),
            else_=72 * 3600,
        )
        query = query.filter(
            or_(
                Complaint.status.in_(["Resolved", "Closed", "Rejected"]),
                func.extract("epoch", func.now() - Complaint.created_at) <= sla_case,
            )
        )

    # 3. Sorting
    if sort == "newest":
        query = query.order_by(Complaint.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Complaint.created_at.asc())
    elif sort == "priority":
        prio_order = case(
            (Complaint.priority == "Critical", 1),
            (Complaint.priority == "High", 2),
            (Complaint.priority == "Normal", 3),
            (Complaint.priority == "Medium", 3),
            (Complaint.priority == "Low", 4),
            else_=5,
        ).asc()
        query = query.order_by(prio_order, Complaint.created_at.desc())
    elif sort == "recently_updated":
        query = query.order_by(Complaint.updated_at.desc())
    elif sort == "unresolved_first":
        unres_order = case(
            (Complaint.status.in_(["Resolved", "Closed", "Rejected"]), 2),
            else_=1,
        ).asc()
        query = query.order_by(unres_order, Complaint.created_at.desc())

    total = query.count()
    rows = query.offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [complaint_payload(complaint, citizen, officer) for complaint, citizen, officer in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": (total + page_size - 1) // page_size if total > 0 else 0,
    }


@router.get("/{complaint_id}")
def get_admin_complaint(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    officer = db.query(User).filter(User.id == complaint.department_id).first() if complaint.department_id else None
    return complaint_payload(complaint, citizen, officer)


@router.patch("/{complaint_id}/assignment")
def assign_complaint(complaint_id: str, payload: AssignmentUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    previous_officer_id = complaint.department_id
    officer = None
    if payload.officer_id is not None:
        officer = db.query(User).filter(User.id == payload.officer_id, User.role == "officer", User.is_active.is_(True)).first()
        if officer is None:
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    allowed_transitions = {
        "Submitted": {"Assigned", "Under Review", "In Progress", "Rejected"},
        "Assigned": {"In Progress", "Rejected"},
        "Under Review": {"Assigned", "In Progress", "Rejected"},
        "In Progress": {"Resolved", "Rejected"},
        "Resolved": {"Closed"},
        "Closed": set(),
        "Rejected": set(),
    }
    if complaint.status == payload.status:
        return {"message": "Status unchanged", "status": complaint.status}
    if payload.status not in allowed_transitions.get(complaint.status, set()):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Cannot change status from {complaint.status} to {payload.status}")
    if payload.status == "Rejected" and not payload.remarks:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="A rejection reason is required")
    if payload.status == "Resolved" and not payload.remarks:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Resolution notes are required")
    
    prev_status = complaint.status
    complaint.status = payload.status
    history = ComplaintStatusHistory(complaint_id=complaint.id, previous_status=prev_status, new_status=payload.status, updated_by=admin.id, remarks=payload.remarks)
    db.add(history)
    
    act_type = "STATUS_CHANGED"
    if payload.status == "Resolved":
        act_type = "COMPLAINT_RESOLVED"
    elif payload.status == "Closed":
        act_type = "COMPLAINT_CLOSED"
        
    record_activity(
        db=db,
        complaint_id=complaint.id,
        activity_type=act_type,
        description=f"Status updated from '{prev_status}' to '{payload.status}'." + (f" Note: {payload.remarks}" if payload.remarks else ""),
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


@router.post("/{complaint_id}/escalate")
def escalate_complaint(complaint_id: str, payload: EscalateRequest, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")

    if complaint.is_escalated:
        return {"message": "Complaint is already escalated", "complaint_id": complaint.complaint_id, "is_escalated": True}

    complaint.is_escalated = True
    complaint.escalated_at = datetime.now(timezone.utc)
    complaint.escalation_reason = payload.reason or "Complaint breached SLA duration and was escalated to administration."

    record_activity(
        db=db,
        complaint_id=complaint.id,
        activity_type="COMPLAINT_ESCALATED",
        description=f"Complaint escalated to administration. Reason: {complaint.escalation_reason}",
        new_value="Escalated",
        user=admin,
    )
    db.commit()
    db.refresh(complaint)
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    officer = db.query(User).filter(User.id == complaint.department_id).first() if complaint.department_id else None
    return complaint_payload(complaint, citizen, officer)


@router.post("/{complaint_id}/reopen-approval")
def approve_reopen(complaint_id: str, payload: ReopenApproval, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")

    if not complaint.reopen_requested:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No active reopening request for this complaint")

    prev_status = complaint.status
    if payload.approved:
        complaint.status = "In Progress"
        complaint.reopen_requested = False
        reopen_note = payload.remarks or f"Reopening request approved by administrator. (Citizen reason: {complaint.reopen_reason})"
        complaint.reopen_reason = None

        db.add(ComplaintStatusHistory(
            complaint_id=complaint.id,
            previous_status=prev_status,
            new_status="In Progress",
            updated_by=admin.id,
            remarks=reopen_note,
        ))
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="COMPLAINT_REOPENED",
            description=f"Complaint reopened to 'In Progress'. {reopen_note}",
            previous_value=prev_status,
            new_value="In Progress",
            user=admin,
        )
    else:
        complaint.reopen_requested = False
        rejection_note = payload.remarks or "Reopening request rejected by administrator."
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="COMPLAINT_REOPEN_REJECTED",
            description=f"Reopening request rejected. {rejection_note}",
            previous_value="Reopen Requested",
            new_value=complaint.status,
            user=admin,
        )
        complaint.reopen_reason = None

    db.commit()
    db.refresh(complaint)
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    officer = db.query(User).filter(User.id == complaint.department_id).first() if complaint.department_id else None
    return complaint_payload(complaint, citizen, officer)


@router.get("/{complaint_id}/assignment-history")
def assignment_history(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    rows = db.query(ComplaintAssignmentHistory).filter(ComplaintAssignmentHistory.complaint_id == complaint.id).order_by(ComplaintAssignmentHistory.created_at.desc()).all()
    return [{"previous_officer_id": item.previous_officer_id, "new_officer_id": item.new_officer_id, "assigned_by": item.assigned_by, "created_at": item.created_at} for item in rows]


@router.get("/{complaint_id}/history")
def get_history(complaint_id: str, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    rows = db.query(ComplaintStatusHistory, User.full_name).join(User, ComplaintStatusHistory.updated_by == User.id).filter(ComplaintStatusHistory.complaint_id == complaint.id).order_by(ComplaintStatusHistory.created_at.desc()).all()
    return [{"previous_status": item.previous_status, "new_status": item.new_status, "updated_by": name, "remarks": item.remarks, "created_at": item.created_at} for item, name in rows]


@router.patch("/{complaint_id}/priority")
def update_priority(complaint_id: str, payload: PriorityUpdate, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    
    old_priority = complaint.priority or "Normal"
    new_priority = payload.priority
    
    if old_priority != new_priority:
        complaint.priority = new_priority
        prio_remarks = f"Priority changed from '{old_priority}' to '{new_priority}'."
        if payload.remarks:
            prio_remarks += f" Remarks: {payload.remarks}"
            
        record_activity(
            db=db,
            complaint_id=complaint.id,
            activity_type="PRIORITY_CHANGED",
            description=prio_remarks,
            previous_value=old_priority,
            new_value=new_priority,
            user=_admin
        )
        db.commit()
        db.refresh(complaint)
        
    citizen = db.query(User).filter(User.id == complaint.user_id).first()
    officer = db.query(User).filter(User.id == complaint.department_id).first() if complaint.department_id else None
    return complaint_payload(complaint, citizen, officer)


@router.patch("/{complaint_id}/department")
def update_department(complaint_id: str, payload: DepartmentUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    complaint = db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()
    if complaint is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found")
    
    valid_departments = set(CATEGORY_DEPT_MAP.values())
    if payload.department_name not in valid_departments:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Invalid department name. Valid departments: {list(valid_departments)}")
    
    old_dept = complaint.assigned_department or CATEGORY_DEPT_MAP.get(complaint.category, "General Municipal Services")
    new_dept = payload.department_name
    
    if old_dept != new_dept:
        complaint.assigned_department = new_dept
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
    officer = db.query(User).filter(User.id == complaint.department_id).first() if complaint.department_id else None
    return complaint_payload(complaint, citizen, officer)
