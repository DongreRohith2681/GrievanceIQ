from pydantic import BaseModel, Field

class PriorityUpdate(BaseModel):
    priority: str = Field(..., pattern="^(Low|Normal|Medium|High|Critical)$", description="Updated complaint priority level")
    remarks: str | None = Field(default=None, max_length=1000, description="Optional remarks for priority update")
