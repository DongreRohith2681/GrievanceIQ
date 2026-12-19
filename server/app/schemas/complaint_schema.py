from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ComplaintCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=10, max_length=5000)
    category: str = Field(min_length=2, max_length=80)
    location: str = Field(min_length=2, max_length=255)
    priority: str = Field(default="Normal", pattern="^(Low|Normal|High|Urgent)$")


class ComplaintUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=150)
    description: str | None = Field(default=None, min_length=10, max_length=5000)
    category: str | None = Field(default=None, min_length=2, max_length=80)
    location: str | None = Field(default=None, min_length=2, max_length=255)
    priority: str | None = Field(default=None, pattern="^(Low|Normal|High|Urgent)$")
    status: str | None = Field(default=None, pattern="^(Submitted|In Progress|Resolved|Rejected)$")
    department_id: int | None = Field(default=None, ge=1)


class ComplaintResponse(BaseModel):
    id: int
    complaint_id: str
    user_id: int
    title: str
    description: str
    category: str
    location: str
    priority: str
    status: str
    department_id: int | None
    assigned_department: str | None = None
    department_name: str | None = None
    is_escalated: bool = False
    is_overdue: bool = False
    reopen_requested: bool = False
    reopen_reason: str | None = None
    image_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReopenRequest(BaseModel):
    reason: str = Field(min_length=5, max_length=2000)


class ReopenApproval(BaseModel):
    approved: bool
    remarks: str | None = Field(default=None, max_length=2000)


class EscalateRequest(BaseModel):
    reason: str | None = Field(default=None, max_length=1000)


class DuplicateCheckRequest(BaseModel):
    description: str = Field(min_length=5, max_length=5000)
    title: str | None = None
    category: str | None = None
    location: str | None = None


class DuplicateComplaintItem(BaseModel):
    complaint_id: str
    title: str
    description: str
    category: str
    department_name: str
    status: str
    similarity_score: float
    created_at: datetime
