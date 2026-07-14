import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class AdmissionCreate(BaseModel):
    patient_id: uuid.UUID
    bed_id: uuid.UUID
    reason: str = Field(min_length=1, max_length=500)


class TransferRequest(BaseModel):
    bed_id: uuid.UUID


class DischargeRequest(BaseModel):
    discharge_notes: str | None = Field(default=None, max_length=1000)


class AdmissionPatientSummary(BaseModel):
    id: uuid.UUID
    patient_number: str
    first_name: str
    last_name: str

    model_config = {"from_attributes": True}


class AdmissionBedSummary(BaseModel):
    id: uuid.UUID
    bed_number: str
    room_number: str

    model_config = {"from_attributes": True}


class AdmissionRead(BaseModel):
    id: uuid.UUID
    status: str
    reason: str
    admitted_at: datetime
    discharged_at: datetime | None
    discharge_notes: str | None
    patient: AdmissionPatientSummary
    department_id: uuid.UUID
    department_name: str
    bed: AdmissionBedSummary

    model_config = {"from_attributes": True}


class PaginatedAdmissions(BaseModel):
    items: list[AdmissionRead]
    total: int
    page: int
    page_size: int
