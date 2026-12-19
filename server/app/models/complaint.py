from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

SLA_HOURS_MAP = {
    "Critical": 24,
    "High": 48,
    "Normal": 72,
    "Medium": 72,
    "Low": 120,
}


class Complaint(Base):
    __tablename__ = "complaints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    complaint_id: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    location: Mapped[str] = mapped_column(String(255), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="Normal")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Submitted")
    department_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    assigned_department: Mapped[str | None] = mapped_column(String(100), nullable=True)
    is_escalated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    escalated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    escalation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reopen_requested: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reopen_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", back_populates="complaints")
    status_history = relationship("ComplaintStatusHistory", back_populates="complaint", cascade="all, delete-orphan", order_by="ComplaintStatusHistory.created_at")
    activities = relationship("ComplaintActivity", back_populates="complaint", cascade="all, delete-orphan", order_by="ComplaintActivity.created_at.asc()")

    @property
    def department_name(self) -> str:
        from app.services.workflow_service import CATEGORY_DEPT_MAP
        return self.assigned_department or CATEGORY_DEPT_MAP.get(self.category, "General Municipal Services")

    @property
    def is_overdue(self) -> bool:
        if self.status in ("Resolved", "Closed", "Rejected"):
            return False
        from datetime import datetime, timezone
        sla_hours = SLA_HOURS_MAP.get(self.priority, 72)
        now = datetime.now(timezone.utc)
        created = self.created_at if self.created_at.tzinfo else self.created_at.replace(tzinfo=timezone.utc)
        return (now - created).total_seconds() > sla_hours * 3600

    @property
    def image_url(self) -> str | None:
        return None
