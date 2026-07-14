import uuid

from pydantic import BaseModel


class InventoryItemRead(BaseModel):
    id: uuid.UUID
    name: str
    category: str
    sku: str
    quantity_on_hand: int
    reorder_level: int
    unit: str
    location: str | None
    low_stock: bool


class PaginatedInventoryItems(BaseModel):
    items: list[InventoryItemRead]
    total: int
    page: int
    page_size: int
