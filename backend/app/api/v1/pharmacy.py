import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.medication import Medication
from app.models.user import User
from app.schemas.medication import MedicationRead, PaginatedMedications

router = APIRouter(prefix="/pharmacy/medications", tags=["pharmacy"])


def _to_read(medication: Medication) -> MedicationRead:
    return MedicationRead(
        id=medication.id,
        name=medication.name,
        category=medication.category,
        unit=medication.unit,
        stock_quantity=medication.stock_quantity,
        reorder_level=medication.reorder_level,
        unit_cost=medication.unit_cost,
        expiry_date=medication.expiry_date,
        low_stock=medication.stock_quantity <= medication.reorder_level,
    )


@router.get("", response_model=PaginatedMedications)
def list_medications(
    search: str | None = Query(default=None),
    low_stock_only: bool = Query(default=False),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedMedications:
    stmt = select(Medication)
    if search:
        stmt = stmt.where(Medication.name.ilike(f"%{search.strip()}%"))
    if low_stock_only:
        stmt = stmt.where(Medication.stock_quantity <= Medication.reorder_level)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Medication.name.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(m) for m in db.scalars(stmt)]
    return PaginatedMedications(items=items, total=total, page=page, page_size=page_size)


@router.get("/{medication_id}", response_model=MedicationRead)
def get_medication(
    medication_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> MedicationRead:
    medication = db.get(Medication, medication_id)
    if not medication:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medication not found")
    return _to_read(medication)
