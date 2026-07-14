import uuid

from pydantic import BaseModel


class BedPatientSummary(BaseModel):
    id: uuid.UUID
    patient_number: str
    first_name: str
    last_name: str

    model_config = {"from_attributes": True}


class BedRead(BaseModel):
    id: uuid.UUID
    bed_number: str
    status: str
    room_id: uuid.UUID
    room_number: str
    building: str
    floor: str
    room_type: str
    department_id: uuid.UUID | None
    department_name: str | None
    current_patient: BedPatientSummary | None

    model_config = {"from_attributes": True}
