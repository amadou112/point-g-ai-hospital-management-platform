import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.inventory_item import InventoryItem
from app.models.user import User
from app.schemas.inventory_item import InventoryItemRead, PaginatedInventoryItems

router = APIRouter(prefix="/inventory/items", tags=["inventory"])


def _to_read(item: InventoryItem) -> InventoryItemRead:
    return InventoryItemRead(
        id=item.id,
        name=item.name,
        category=item.category,
        sku=item.sku,
        quantity_on_hand=item.quantity_on_hand,
        reorder_level=item.reorder_level,
        unit=item.unit,
        location=item.location,
        low_stock=item.quantity_on_hand <= item.reorder_level,
    )


@router.get("", response_model=PaginatedInventoryItems)
def list_inventory_items(
    search: str | None = Query(default=None),
    low_stock_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedInventoryItems:
    stmt = select(InventoryItem)
    if search:
        stmt = stmt.where(InventoryItem.name.ilike(f"%{search.strip()}%"))
    if low_stock_only:
        stmt = stmt.where(InventoryItem.quantity_on_hand <= InventoryItem.reorder_level)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(InventoryItem.name.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(i) for i in db.scalars(stmt)]
    return PaginatedInventoryItems(items=items, total=total, page=page, page_size=page_size)


@router.get("/{item_id}", response_model=InventoryItemRead)
def get_inventory_item(
    item_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> InventoryItemRead:
    item = db.get(InventoryItem, item_id)
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Inventory item not found")
    return _to_read(item)
