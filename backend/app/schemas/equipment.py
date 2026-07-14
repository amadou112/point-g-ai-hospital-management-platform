import uuid
from datetime import date

from pydantic import BaseModel


class EquipmentRead(BaseModel):
    id: uuid.UUID
    name: str
    category: str
    serial_number: str
    department_name: str | None
    status: str
    last_serviced_at: date | None
    next_service_due: date | None


class PaginatedEquipment(BaseModel):
    items: list[EquipmentRead]
    total: int
    page: int
    page_size: int
