import uuid
from datetime import datetime

from pydantic import BaseModel


class EmergencyCaseRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID | None
    patient_name: str | None
    triage_level: int
    chief_complaint: str
    arrival_at: datetime
    status: str
    bed_number: str | None


class PaginatedEmergencyCases(BaseModel):
    items: list[EmergencyCaseRead]
    total: int
    page: int
    page_size: int
