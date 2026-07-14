from datetime import date

from pydantic import BaseModel


class DepartmentOccupancy(BaseModel):
    department_id: str
    department_name: str
    beds_total: int
    beds_occupied: int
    occupancy_rate: float


class AdmissionsTrendPoint(BaseModel):
    day: date
    admissions: int
    discharges: int


class FinancialSummary(BaseModel):
    total_invoiced: float
    total_paid: float
    total_pending: float
    total_overdue: float
    by_category: dict[str, float]
