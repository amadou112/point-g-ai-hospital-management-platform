import uuid
from datetime import date, datetime

from pydantic import BaseModel


class PurchaseOrderRead(BaseModel):
    id: uuid.UUID
    order_number: str
    vendor_name: str
    status: str
    total_amount: float
    ordered_at: datetime
    expected_delivery_at: date | None

    model_config = {"from_attributes": True}


class PaginatedPurchaseOrders(BaseModel):
    items: list[PurchaseOrderRead]
    total: int
    page: int
    page_size: int
