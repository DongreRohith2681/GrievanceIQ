from pydantic import BaseModel, Field

class PriorityUpdate(BaseModel):
    priority: str = Field(..., pattern="^(Low|Normal|Medium|High|Critical)$", description="Updated complaint priority level")
