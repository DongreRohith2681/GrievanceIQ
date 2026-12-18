from pydantic import BaseModel, Field

class DepartmentUpdate(BaseModel):
    department_name: str = Field(..., min_length=2, max_length=100, description="New department name for the complaint")
    remarks: str | None = Field(default=None, max_length=500, description="Optional reason for department reassignment")
