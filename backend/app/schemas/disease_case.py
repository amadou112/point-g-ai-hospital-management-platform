import uuid
from datetime import datetime

from pydantic import BaseModel


class DiseaseCaseRead(BaseModel):
    id: uuid.UUID
    condition_name: str
    department_name: str | None
    patient_id: uuid.UUID | None
    reported_at: datetime
    status: str
    severity: str


class PaginatedDiseaseCases(BaseModel):
    items: list[DiseaseCaseRead]
    total: int
    page: int
    page_size: int
