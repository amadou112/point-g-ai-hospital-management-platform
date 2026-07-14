import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.emergency_case import EmergencyCase
from app.models.user import User
from app.schemas.emergency_case import EmergencyCaseRead, PaginatedEmergencyCases

router = APIRouter(prefix="/emergency/cases", tags=["emergency"])


def _to_read(case: EmergencyCase) -> EmergencyCaseRead:
    return EmergencyCaseRead(
        id=case.id,
        patient_id=case.patient_id,
        patient_name=f"{case.patient.first_name} {case.patient.last_name}" if case.patient else None,
        triage_level=case.triage_level,
        chief_complaint=case.chief_complaint,
        arrival_at=case.arrival_at,
        status=case.status,
        bed_number=case.bed.bed_number if case.bed else None,
    )


@router.get("", response_model=PaginatedEmergencyCases)
def list_emergency_cases(
    status_filter: str | None = Query(default=None, alias="status"),
    triage_level: int | None = Query(default=None, ge=1, le=5),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedEmergencyCases:
    stmt = select(EmergencyCase).options(
        selectinload(EmergencyCase.patient), selectinload(EmergencyCase.bed)
    )
    if status_filter:
        stmt = stmt.where(EmergencyCase.status == status_filter)
    if triage_level:
        stmt = stmt.where(EmergencyCase.triage_level == triage_level)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = (
        stmt.order_by(EmergencyCase.triage_level.asc(), EmergencyCase.arrival_at.asc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [_to_read(c) for c in db.scalars(stmt)]
    return PaginatedEmergencyCases(items=items, total=total, page=page, page_size=page_size)


@router.get("/{case_id}", response_model=EmergencyCaseRead)
def get_emergency_case(
    case_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EmergencyCaseRead:
    case = db.get(
        EmergencyCase,
        case_id,
        options=[selectinload(EmergencyCase.patient), selectinload(EmergencyCase.bed)],
    )
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Emergency case not found")
    return _to_read(case)
