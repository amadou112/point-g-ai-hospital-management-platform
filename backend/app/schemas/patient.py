import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field


class PatientBase(BaseModel):
    first_name: str = Field(min_length=1, max_length=150)
    last_name: str = Field(min_length=1, max_length=150)
    date_of_birth: date
    gender: str = Field(pattern="^(male|female|other)$")
    phone: str | None = Field(default=None, max_length=30)
    region: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    insurance_category: str = Field(default="cash", pattern="^(cash|insurance|government|charity)$")


class PatientCreate(PatientBase):
    pass


class PatientUpdate(BaseModel):
    first_name: str | None = Field(default=None, min_length=1, max_length=150)
    last_name: str | None = Field(default=None, min_length=1, max_length=150)
    date_of_birth: date | None = None
    gender: str | None = Field(default=None, pattern="^(male|female|other)$")
    phone: str | None = Field(default=None, max_length=30)
    region: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=500)
    insurance_category: str | None = Field(default=None, pattern="^(cash|insurance|government|charity)$")


class PatientRead(PatientBase):
    id: uuid.UUID
    patient_number: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PatientListItem(BaseModel):
    id: uuid.UUID
    patient_number: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    phone: str | None
    region: str | None
    insurance_category: str

    model_config = {"from_attributes": True}


class PaginatedPatients(BaseModel):
    items: list[PatientListItem]
    total: int
    page: int
    page_size: int


class DuplicateCandidate(BaseModel):
    id: uuid.UUID
    patient_number: str
    first_name: str
    last_name: str
    date_of_birth: date
    phone: str | None

    model_config = {"from_attributes": True}


class DuplicatePatientError(BaseModel):
    detail: str = "Possible duplicate patient found"
    candidates: list[DuplicateCandidate]
