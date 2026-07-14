import uuid
from datetime import date, datetime

from pydantic import BaseModel


class InvoiceRead(BaseModel):
    id: uuid.UUID
    patient_id: uuid.UUID
    patient_name: str
    invoice_number: str
    category: str
    amount: float
    status: str
    issued_at: datetime
    due_at: date | None


class PaginatedInvoices(BaseModel):
    items: list[InvoiceRead]
    total: int
    page: int
    page_size: int
