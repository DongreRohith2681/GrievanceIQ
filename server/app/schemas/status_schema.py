from datetime import datetime

from pydantic import BaseModel, Field


STATUSES = ("Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected")


class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(Submitted|Under Review|Assigned|In Progress|Resolved|Rejected)$")
    remarks: str | None = Field(default=None, max_length=2000)


class StatusHistoryResponse(BaseModel):
    previous_status: str
    new_status: str
    updated_by: str
    remarks: str | None
    created_at: datetime
