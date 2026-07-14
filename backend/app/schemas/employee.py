import uuid
from datetime import date

from pydantic import BaseModel


class EmployeeRead(BaseModel):
    id: uuid.UUID
    employee_number: str
    full_name: str
    job_title: str
    employment_status: str
    phone: str | None
    email: str | None
    hire_date: date | None
    department_name: str | None


class PaginatedEmployees(BaseModel):
    items: list[EmployeeRead]
    total: int
    page: int
    page_size: int
