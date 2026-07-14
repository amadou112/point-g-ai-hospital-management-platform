import uuid
from datetime import datetime

from pydantic import BaseModel


class AppointmentRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    provider_name: str | None
    department_name: str | None
    scheduled_at: datetime
    duration_minutes: int
    status: str
    reason: str


class PaginatedAppointments(BaseModel):
    items: list[AppointmentRead]
    total: int
    page: int
    page_size: int
