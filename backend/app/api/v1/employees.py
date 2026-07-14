import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.employee import Employee
from app.models.user import User
from app.schemas.employee import EmployeeRead, PaginatedEmployees

router = APIRouter(prefix="/staff/employees", tags=["staff"])


def _to_read(employee: Employee) -> EmployeeRead:
    return EmployeeRead(
        id=employee.id,
        employee_number=employee.employee_number,
        full_name=employee.full_name,
        job_title=employee.job_title,
        employment_status=employee.employment_status,
        phone=employee.phone,
        email=employee.email,
        hire_date=employee.hire_date,
        department_name=employee.department.name if employee.department else None,
    )


@router.get("", response_model=PaginatedEmployees)
def list_employees(
    search: str | None = Query(default=None),
    department_id: uuid.UUID | None = Query(default=None),
    employment_status: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedEmployees:
    stmt = select(Employee).options(selectinload(Employee.department))
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(Employee.full_name.ilike(pattern))
    if department_id:
        stmt = stmt.where(Employee.department_id == department_id)
    if employment_status:
        stmt = stmt.where(Employee.employment_status == employment_status)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Employee.full_name.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(e) for e in db.scalars(stmt)]
    return PaginatedEmployees(items=items, total=total, page=page, page_size=page_size)


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(
    employee_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EmployeeRead:
    employee = db.get(Employee, employee_id, options=[selectinload(Employee.department)])
    if not employee:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")
    return _to_read(employee)
