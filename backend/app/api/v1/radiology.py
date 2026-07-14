import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.imaging_order import ImagingOrder
from app.models.user import User
from app.schemas.imaging_order import ImagingOrderRead, PaginatedImagingOrders

router = APIRouter(prefix="/radiology/orders", tags=["radiology"])


def _to_read(order: ImagingOrder) -> ImagingOrderRead:
    return ImagingOrderRead(
        id=order.id,
        patient_id=order.patient_id,
        patient_name=f"{order.patient.first_name} {order.patient.last_name}",
        ordered_by_name=order.ordered_by.full_name if order.ordered_by else None,
        modality=order.modality,
        body_part=order.body_part,
        status=order.status,
        ordered_at=order.ordered_at,
        completed_at=order.completed_at,
        report_summary=order.report_summary,
    )


@router.get("", response_model=PaginatedImagingOrders)
def list_imaging_orders(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    modality: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedImagingOrders:
    stmt = select(ImagingOrder).options(
        selectinload(ImagingOrder.patient), selectinload(ImagingOrder.ordered_by)
    )
    if patient_id:
        stmt = stmt.where(ImagingOrder.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(ImagingOrder.status == status_filter)
    if modality:
        stmt = stmt.where(ImagingOrder.modality == modality)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(ImagingOrder.ordered_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(o) for o in db.scalars(stmt)]
    return PaginatedImagingOrders(items=items, total=total, page=page, page_size=page_size)


@router.get("/{order_id}", response_model=ImagingOrderRead)
def get_imaging_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ImagingOrderRead:
    order = db.get(
        ImagingOrder,
        order_id,
        options=[selectinload(ImagingOrder.patient), selectinload(ImagingOrder.ordered_by)],
    )
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Imaging order not found")
    return _to_read(order)
