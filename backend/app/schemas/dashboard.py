from datetime import datetime

from pydantic import BaseModel


class ExecutiveSummary(BaseModel):
    patients_registered_today: int
    current_inpatients: int
    total_patients: int
    total_employees: int
    total_departments: int
    beds_total: int
    beds_occupied: int
    beds_available: int
    bed_occupancy_rate: float
    generated_at: datetime
