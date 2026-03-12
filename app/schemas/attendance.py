import datetime
from enum import Enum

from pydantic import BaseModel, Field


class AttendanceStatusEnum(str, Enum):
    PRESENT = "Present"
    ABSENT = "Absent"


class AttendanceCreate(BaseModel):
    employeeId: str = Field(..., min_length=1)
    date: datetime.date
    status: AttendanceStatusEnum


class AttendanceResponse(BaseModel):
    employeeId: str
    employeeName: str
    date: datetime.date
    status: AttendanceStatusEnum
