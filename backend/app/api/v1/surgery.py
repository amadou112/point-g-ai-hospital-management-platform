import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.surgery import Surgery
from app.models.user import User
from app.schemas.surgery import PaginatedSurgeries, SurgeryRead

router = APIRouter(prefix="/surgery/cases", tags=["surgery"])


def _to_read(surgery: Surgery) -> SurgeryRead:
    return SurgeryRead(
        id=surgery.id,
        patient_id=surgery.patient_id,
        patient_name=f"{surgery.patient.first_name} {surgery.patient.last_name}",
        surgeon_name=surgery.surgeon.full_name if surgery.surgeon else None,
        procedure_name=surgery.procedure_name,
        operating_room=surgery.operating_room,
        scheduled_at=surgery.scheduled_at,
        duration_minutes=surgery.duration_minutes,
        status=surgery.status,
    )


@router.get("", response_model=PaginatedSurgeries)
def list_surgeries(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedSurgeries:
    stmt = select(Surgery).options(selectinload(Surgery.patient), selectinload(Surgery.surgeon))
    if patient_id:
        stmt = stmt.where(Surgery.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(Surgery.status == status_filter)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Surgery.scheduled_at.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(s) for s in db.scalars(stmt)]
    return PaginatedSurgeries(items=items, total=total, page=page, page_size=page_size)


@router.get("/{surgery_id}", response_model=SurgeryRead)
def get_surgery(
    surgery_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> SurgeryRead:
    surgery = db.get(
        Surgery, surgery_id, options=[selectinload(Surgery.patient), selectinload(Surgery.surgeon)]
    )
    if not surgery:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Surgery not found")
    return _to_read(surgery)
