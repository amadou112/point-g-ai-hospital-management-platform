import uuid
from datetime import datetime

from pydantic import BaseModel


class EncounterRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    clinician_name: str | None
    department_name: str | None
    encounter_type: str
    status: str
    visit_at: datetime
    chief_complaint: str
    diagnosis: str | None
    notes: str | None
    temperature_c: float | None
    heart_rate: int | None
    blood_pressure: str | None
    respiratory_rate: int | None
    spo2: int | None


class PaginatedEncounters(BaseModel):
    items: list[EncounterRead]
    total: int
    page: int
    page_size: int
