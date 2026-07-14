import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.lab_order import LabOrder
from app.models.user import User
from app.schemas.lab_order import LabOrderRead, PaginatedLabOrders

router = APIRouter(prefix="/laboratory/orders", tags=["laboratory"])


def _to_read(order: LabOrder) -> LabOrderRead:
    return LabOrderRead(
        id=order.id,
        patient_id=order.patient_id,
        patient_name=f"{order.patient.first_name} {order.patient.last_name}",
        ordered_by_name=order.ordered_by.full_name if order.ordered_by else None,
        test_name=order.test_name,
        status=order.status,
        ordered_at=order.ordered_at,
        completed_at=order.completed_at,
        result_value=order.result_value,
        result_flag=order.result_flag,
    )


@router.get("", response_model=PaginatedLabOrders)
def list_lab_orders(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedLabOrders:
    stmt = select(LabOrder).options(selectinload(LabOrder.patient), selectinload(LabOrder.ordered_by))
    if patient_id:
        stmt = stmt.where(LabOrder.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(LabOrder.status == status_filter)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(LabOrder.ordered_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(o) for o in db.scalars(stmt)]
    return PaginatedLabOrders(items=items, total=total, page=page, page_size=page_size)


@router.get("/{order_id}", response_model=LabOrderRead)
def get_lab_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> LabOrderRead:
    order = db.get(
        LabOrder, order_id, options=[selectinload(LabOrder.patient), selectinload(LabOrder.ordered_by)]
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lab order not found")
    return _to_read(order)
