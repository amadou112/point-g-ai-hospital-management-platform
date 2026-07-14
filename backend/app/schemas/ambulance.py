import uuid
from datetime import datetime

from pydantic import BaseModel


class AmbulanceRead(BaseModel):
    id: uuid.UUID
    vehicle_number: str
    status: str
    current_location: str | None
    driver_name: str | None
    last_dispatch_at: datetime | None


class PaginatedAmbulances(BaseModel):
    items: list[AmbulanceRead]
    total: int
    page: int
    page_size: int
