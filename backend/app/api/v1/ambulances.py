import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.ambulance import Ambulance
from app.models.user import User
from app.schemas.ambulance import AmbulanceRead, PaginatedAmbulances

router = APIRouter(prefix="/ambulances", tags=["ambulances"])


def _to_read(ambulance: Ambulance) -> AmbulanceRead:
    return AmbulanceRead(
        id=ambulance.id,
        vehicle_number=ambulance.vehicle_number,
        status=ambulance.status,
        current_location=ambulance.current_location,
        driver_name=ambulance.driver.full_name if ambulance.driver else None,
        last_dispatch_at=ambulance.last_dispatch_at,
    )


@router.get("", response_model=PaginatedAmbulances)
def list_ambulances(
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedAmbulances:
    stmt = select(Ambulance).options(selectinload(Ambulance.driver))
    if status_filter:
        stmt = stmt.where(Ambulance.status == status_filter)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Ambulance.vehicle_number.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(a) for a in db.scalars(stmt)]
    return PaginatedAmbulances(items=items, total=total, page=page, page_size=page_size)


@router.get("/{ambulance_id}", response_model=AmbulanceRead)
def get_ambulance(
    ambulance_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> AmbulanceRead:
    ambulance = db.get(Ambulance, ambulance_id, options=[selectinload(Ambulance.driver)])
    if not ambulance:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ambulance not found")
    return _to_read(ambulance)
