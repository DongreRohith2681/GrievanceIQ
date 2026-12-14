from datetime import datetime

from pydantic import BaseModel, Field


STATUSES = ("Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected")
OFFICER_STATUSES = ("Pending", "In Progress", "Resolved")


class StatusUpdate(BaseModel):
    status: str = Field(pattern="^(Submitted|Under Review|Assigned|In Progress|Resolved|Rejected)$")
    remarks: str | None = Field(default=None, max_length=2000)


class OfficerStatusUpdate(BaseModel):
    status: str = Field(pattern="^(Pending|In Progress|Resolved|Rejected)$")
    remarks: str | None = Field(default=None, min_length=1, max_length=2000)


class StatusHistoryResponse(BaseModel):
    previous_status: str
    new_status: str
    updated_by: str
    remarks: str | None
    created_at: datetime
