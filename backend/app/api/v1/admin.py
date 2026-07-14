import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import require_permissions
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.rbac import Role
from app.models.user import User
from app.schemas.admin import (
    AuditLogRead,
    PaginatedAuditLog,
    PaginatedUsers,
    RoleRead,
    UserRead,
)

router = APIRouter(prefix="/admin", tags=["administration"])


def _user_to_read(user: User) -> UserRead:
    return UserRead(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        role_name=user.role.name,
        is_active=user.is_active,
    )


@router.get("/users", response_model=PaginatedUsers)
def list_users(
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("admin:manage")),
) -> PaginatedUsers:
    stmt = select(User).options(selectinload(User.role))
    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(User.full_name.ilike(pattern))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(User.full_name.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_user_to_read(u) for u in db.scalars(stmt)]
    return PaginatedUsers(items=items, total=total, page=page, page_size=page_size)


@router.get("/roles", response_model=list[RoleRead])
def list_roles(
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("admin:manage")),
) -> list[RoleRead]:
    stmt = select(Role).options(selectinload(Role.permissions), selectinload(Role.users))
    return [
        RoleRead(
            id=role.id,
            name=role.name,
            description=role.description,
            permission_codes=sorted(p.code for p in role.permissions),
            user_count=len(role.users),
        )
        for role in db.scalars(stmt)
    ]


def _audit_to_read(entry: AuditLog, user_names: dict[uuid.UUID, str]) -> AuditLogRead:
    return AuditLogRead(
        id=entry.id,
        user_name=user_names.get(entry.user_id) if entry.user_id else None,
        action=entry.action,
        entity_type=entry.entity_type,
        entity_id=entry.entity_id,
        ip_address=entry.ip_address,
        created_at=entry.created_at,
    )


@router.get("/audit-log", response_model=PaginatedAuditLog)
def list_audit_log(
    action: str | None = Query(default=None),
    entity_type: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("admin:manage")),
) -> PaginatedAuditLog:
    stmt = select(AuditLog)
    if action:
        stmt = stmt.where(AuditLog.action == action)
    if entity_type:
        stmt = stmt.where(AuditLog.entity_type == entity_type)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(AuditLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    entries = list(db.scalars(stmt))

    user_ids = {e.user_id for e in entries if e.user_id}
    user_names: dict[uuid.UUID, str] = {}
    if user_ids:
        for user in db.scalars(select(User).where(User.id.in_(user_ids))):
            user_names[user.id] = user.full_name

    items = [_audit_to_read(e, user_names) for e in entries]
    return PaginatedAuditLog(items=items, total=total, page=page, page_size=page_size)
