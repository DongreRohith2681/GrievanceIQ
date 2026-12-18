from sqlalchemy.orm import Session
from app.models.complaint_activity import ComplaintActivity
from app.models.user import User

def record_activity(
    db: Session,
    complaint_id: int,
    activity_type: str,
    description: str,
    previous_value: str | None = None,
    new_value: str | None = None,
    user: User | None = None,
    user_id: int | None = None,
    user_role: str | None = None
) -> ComplaintActivity:
    perf_id = user.id if user else user_id
    perf_role = user.role if user else user_role
    
    activity = ComplaintActivity(
        complaint_id=complaint_id,
        activity_type=activity_type,
        previous_value=previous_value,
        new_value=new_value,
        description=description,
        performed_by_id=perf_id,
        performed_by_role=perf_role
    )
    db.add(activity)
    return activity
