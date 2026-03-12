import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.employee import Employee
from app.models.attendance import Attendance, AttendanceStatus
from app.schemas.attendance import AttendanceCreate, AttendanceResponse

router = APIRouter(prefix="/attendance", tags=["Attendance"])


def _to_response(record: Attendance) -> AttendanceResponse:
    return AttendanceResponse(
        employeeId=record.employee.employee_id,
        employeeName=record.employee.full_name,
        date=record.date,
        status=record.status.value,
    )


@router.get("", response_model=list[AttendanceResponse])
def list_attendance(
    date: datetime.date | None = Query(None, description="Filter by specific date (YYYY-MM-DD)"),
    employeeId: str | None = Query(None, description="Filter by employee ID"),
    db: Session = Depends(get_db),
):
    """Returns all attendance records. Supports ?date= and ?employeeId= filters."""
    query = db.query(Attendance).join(Employee)

    if employeeId:
        query = query.filter(Employee.employee_id == employeeId)

    if date:
        query = query.filter(Attendance.date == date)

    records = query.order_by(Attendance.date.desc(), Employee.employee_id).all()
    return [_to_response(r) for r in records]


@router.get("/employee/{employee_id}", response_model=list[AttendanceResponse])
def get_attendance_by_employee(employee_id: str, db: Session = Depends(get_db)):
    """Returns all attendance records for a specific employee."""
    records = (
        db.query(Attendance)
        .join(Employee)
        .filter(Employee.employee_id == employee_id)
        .order_by(Attendance.date.desc())
        .all()
    )
    return [_to_response(r) for r in records]


@router.post("", response_model=AttendanceResponse, status_code=status.HTTP_201_CREATED)
def mark_attendance(payload: AttendanceCreate, db: Session = Depends(get_db)):
    """Marks attendance for an employee on a given date."""
    employee = db.query(Employee).filter(Employee.employee_id == payload.employeeId).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": f"Employee '{payload.employeeId}' not found"},
        )

    existing = (
        db.query(Attendance)
        .filter(Attendance.employee_id == employee.id, Attendance.date == payload.date)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": f"Attendance for '{payload.employeeId}' on {payload.date} already exists"},
        )

    record = Attendance(
        employee_id=employee.id,
        date=payload.date,
        status=AttendanceStatus(payload.status.value),
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return _to_response(record)
