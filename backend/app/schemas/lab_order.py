import uuid
from datetime import datetime

from pydantic import BaseModel


class LabOrderRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    ordered_by_name: str | None
    test_name: str
    status: str
    ordered_at: datetime
    completed_at: datetime | None
    result_value: str | None
    result_flag: str | None


class PaginatedLabOrders(BaseModel):
    items: list[LabOrderRead]
    total: int
    page: int
    page_size: int
