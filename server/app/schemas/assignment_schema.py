from pydantic import BaseModel, Field


class AssignmentUpdate(BaseModel):
    officer_id: int | None = Field(default=None, ge=1)
