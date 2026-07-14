import uuid
from datetime import datetime

from pydantic import BaseModel


class UserRead(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role_name: str
    is_active: bool


class PaginatedUsers(BaseModel):
    items: list[UserRead]
    total: int
    page: int
    page_size: int


class RoleRead(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    permission_codes: list[str]
    user_count: int


class AuditLogRead(BaseModel):
    id: uuid.UUID
    user_name: str | None
    action: str
    entity_type: str
    entity_id: str | None
    ip_address: str | None
    created_at: datetime


class PaginatedAuditLog(BaseModel):
    items: list[AuditLogRead]
    total: int
    page: int
    page_size: int
