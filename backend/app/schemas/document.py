import uuid
from datetime import datetime

from pydantic import BaseModel


class DocumentRead(BaseModel):
    id: uuid.UUID
    title: str
    category: str
    patient_name: str | None
    uploaded_by_name: str | None
    file_type: str
    uploaded_at: datetime


class PaginatedDocuments(BaseModel):
    items: list[DocumentRead]
    total: int
    page: int
    page_size: int
