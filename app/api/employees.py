from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeResponse

router = APIRouter(prefix="/employees", tags=["Employees"])


def _to_response(emp: Employee) -> EmployeeResponse:
    return EmployeeResponse(
        employeeId=emp.employee_id,
        fullName=emp.full_name,
        email=emp.email,
        department=emp.department,
    )


@router.get("", response_model=list[EmployeeResponse])
def list_employees(db: Session = Depends(get_db)):
    """Returns array of all employees."""
    employees = db.query(Employee).order_by(Employee.created_at.desc()).all()
    return [_to_response(e) for e in employees]


@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: str, db: Session = Depends(get_db)):
    """Returns a single employee by employeeId."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Employee not found"},
        )
    return _to_response(employee)


@router.post("", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(payload: EmployeeCreate, db: Session = Depends(get_db)):
    """Creates a new employee."""
    existing = db.query(Employee).filter(Employee.employee_id == payload.employeeId).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"message": f"Employee with ID '{payload.employeeId}' already exists"},
        )

    employee = Employee(
        employee_id=payload.employeeId,
        full_name=payload.fullName,
        email=payload.email,
        department=payload.department,
    )
    db.add(employee)
    db.commit()
    db.refresh(employee)
    return _to_response(employee)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee(employee_id: str, db: Session = Depends(get_db)):
    """Deletes an employee and all their attendance records."""
    employee = db.query(Employee).filter(Employee.employee_id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"message": "Employee not found"},
        )
    db.delete(employee)
    db.commit()
