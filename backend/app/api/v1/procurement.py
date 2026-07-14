import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.purchase_order import PurchaseOrder
from app.models.user import User
from app.schemas.purchase_order import PaginatedPurchaseOrders, PurchaseOrderRead

router = APIRouter(prefix="/procurement/orders", tags=["procurement"])


@router.get("", response_model=PaginatedPurchaseOrders)
def list_purchase_orders(
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedPurchaseOrders:
    stmt = select(PurchaseOrder)
    if status_filter:
        stmt = stmt.where(PurchaseOrder.status == status_filter)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(PurchaseOrder.ordered_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [PurchaseOrderRead.model_validate(o) for o in db.scalars(stmt)]
    return PaginatedPurchaseOrders(items=items, total=total, page=page, page_size=page_size)


@router.get("/{order_id}", response_model=PurchaseOrderRead)
def get_purchase_order(
    order_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PurchaseOrder:
    order = db.get(PurchaseOrder, order_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Purchase order not found")
    return order
