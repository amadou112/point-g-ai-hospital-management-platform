import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.equipment import Equipment
from app.models.user import User
from app.schemas.equipment import EquipmentRead, PaginatedEquipment

router = APIRouter(prefix="/equipment", tags=["equipment"])


def _to_read(equipment: Equipment) -> EquipmentRead:
    return EquipmentRead(
        id=equipment.id,
        name=equipment.name,
        category=equipment.category,
        serial_number=equipment.serial_number,
        department_name=equipment.department.name if equipment.department else None,
        status=equipment.status,
        last_serviced_at=equipment.last_serviced_at,
        next_service_due=equipment.next_service_due,
    )


@router.get("", response_model=PaginatedEquipment)
def list_equipment(
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedEquipment:
    stmt = select(Equipment).options(selectinload(Equipment.department))
    if status_filter:
        stmt = stmt.where(Equipment.status == status_filter)
    if search:
        stmt = stmt.where(Equipment.name.ilike(f"%{search.strip()}%"))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Equipment.name.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(e) for e in db.scalars(stmt)]
    return PaginatedEquipment(items=items, total=total, page=page, page_size=page_size)


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(
    equipment_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EquipmentRead:
    equipment = db.get(Equipment, equipment_id, options=[selectinload(Equipment.department)])
    if not equipment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Equipment not found")
    return _to_read(equipment)
