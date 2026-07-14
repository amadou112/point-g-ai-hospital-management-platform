import uuid
from datetime import datetime

from pydantic import BaseModel


class SurgeryRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    surgeon_name: str | None
    procedure_name: str
    operating_room: str
    scheduled_at: datetime
    duration_minutes: int | None
    status: str


class PaginatedSurgeries(BaseModel):
    items: list[SurgeryRead]
    total: int
    page: int
    page_size: int
