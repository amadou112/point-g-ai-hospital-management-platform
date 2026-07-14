import uuid
from datetime import date


from pydantic import BaseModel


class MedicationRead(BaseModel):
    id: uuid.UUID
    name: str
    category: str
    unit: str
    stock_quantity: int
    reorder_level: int
    unit_cost: float
    expiry_date: date | None
    low_stock: bool

    model_config = {"from_attributes": True}


class PaginatedMedications(BaseModel):
    items: list[MedicationRead]
    total: int
    page: int
    page_size: int
