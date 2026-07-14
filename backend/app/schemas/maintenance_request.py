import uuid
from datetime import datetime

from pydantic import BaseModel


class MaintenanceRequestRead(BaseModel):
    id: uuid.UUID
    location: str
    department_name: str | None
    issue_description: str
    priority: str
    status: str
    reported_at: datetime
    resolved_at: datetime | None


class PaginatedMaintenanceRequests(BaseModel):
    items: list[MaintenanceRequestRead]
    total: int
    page: int
    page_size: int
