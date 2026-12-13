from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.complaint import Complaint
from app.models.user import User
from app.utils.dependencies import require_admin

router = APIRouter(prefix="/admin/users", tags=["Admin Users"])

class RoleUpdate(BaseModel):
    role: str = Field(pattern="^(citizen|officer|admin)$")


def user_summary(user: User) -> dict:
    return {"id": user.id, "full_name": user.full_name, "email": user.email, "role": user.role, "is_active": user.is_active, "created_at": user.created_at}

@router.get("")
def list_users(search: str | None = None, role: str | None = Query(None, pattern="^(citizen|officer|admin)$"), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    query = db.query(User)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(User.full_name.ilike(term), User.email.ilike(term), func.cast(User.id, str).ilike(term)))
    if role:
        query = query.filter(User.role == role)
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [user_summary(user) for user in users], "total": total, "page": page, "page_size": page_size, "pages": (total + page_size - 1) // page_size}

@router.get("/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db), _admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    total = db.query(func.count(Complaint.id)).filter(Complaint.user_id == user.id).scalar() or 0
    resolved = db.query(func.count(Complaint.id)).filter(Complaint.user_id == user.id, Complaint.status == "Resolved").scalar() or 0
    pending = db.query(func.count(Complaint.id)).filter(Complaint.user_id == user.id, Complaint.status.in_(["Submitted", "Pending", "Under Review"])).scalar() or 0
    complaints = db.query(Complaint).filter(Complaint.user_id == user.id).order_by(Complaint.created_at.desc()).all()
    return {**user_summary(user), "total_complaints": total, "resolved_complaints": resolved, "pending_complaints": pending, "complaints": [{"complaint_id": item.complaint_id, "title": item.title, "status": item.status, "created_at": item.created_at} for item in complaints]}

@router.patch("/{user_id}/role")
def update_role(user_id: int, payload: RoleUpdate, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id and payload.role != "admin":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="You cannot remove your own admin access")
    user.role = payload.role
    db.commit()
    db.refresh(user)
    return user_summary(user)
