from pydantic import BaseModel, EmailStr, Field


class EmployeeCreate(BaseModel):
    employeeId: str = Field(..., min_length=1, max_length=50)
    fullName: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    department: str = Field(..., min_length=1, max_length=100)


class EmployeeResponse(BaseModel):
    employeeId: str
    fullName: str
    email: str
    department: str

    model_config = {"from_attributes": True}
