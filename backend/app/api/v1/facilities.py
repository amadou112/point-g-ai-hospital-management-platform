import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.maintenance_request import MaintenanceRequest
from app.models.user import User
from app.schemas.maintenance_request import MaintenanceRequestRead, PaginatedMaintenanceRequests

router = APIRouter(prefix="/facilities/requests", tags=["facilities"])


def _to_read(request: MaintenanceRequest) -> MaintenanceRequestRead:
    return MaintenanceRequestRead(
        id=request.id,
        location=request.location,
        department_name=request.department.name if request.department else None,
        issue_description=request.issue_description,
        priority=request.priority,
        status=request.status,
        reported_at=request.reported_at,
        resolved_at=request.resolved_at,
    )


@router.get("", response_model=PaginatedMaintenanceRequests)
def list_maintenance_requests(
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedMaintenanceRequests:
    stmt = select(MaintenanceRequest).options(selectinload(MaintenanceRequest.department))
    if status_filter:
        stmt = stmt.where(MaintenanceRequest.status == status_filter)
    if priority:
        stmt = stmt.where(MaintenanceRequest.priority == priority)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = (
        stmt.order_by(MaintenanceRequest.reported_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [_to_read(r) for r in db.scalars(stmt)]
    return PaginatedMaintenanceRequests(items=items, total=total, page=page, page_size=page_size)


@router.get("/{request_id}", response_model=MaintenanceRequestRead)
def get_maintenance_request(
    request_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> MaintenanceRequestRead:
    request_obj = db.get(
        MaintenanceRequest, request_id, options=[selectinload(MaintenanceRequest.department)]
    )
    if not request_obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Maintenance request not found")
    return _to_read(request_obj)
