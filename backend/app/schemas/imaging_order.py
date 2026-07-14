import uuid
from datetime import datetime

from pydantic import BaseModel


class ImagingOrderRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    ordered_by_name: str | None
    modality: str
    body_part: str
    status: str
    ordered_at: datetime
    completed_at: datetime | None
    report_summary: str | None


class PaginatedImagingOrders(BaseModel):
    items: list[ImagingOrderRead]
    total: int
    page: int
    page_size: int
