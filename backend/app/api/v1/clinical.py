import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.encounter import Encounter
from app.models.user import User
from app.schemas.encounter import EncounterRead, PaginatedEncounters

router = APIRouter(prefix="/clinical/encounters", tags=["clinical"])


def _to_read(encounter: Encounter) -> EncounterRead:
    return EncounterRead(
        id=encounter.id,
        patient_id=encounter.patient_id,
        patient_name=f"{encounter.patient.first_name} {encounter.patient.last_name}",
        clinician_name=encounter.clinician.full_name if encounter.clinician else None,
        department_name=encounter.department.name if encounter.department else None,
        encounter_type=encounter.encounter_type,
        status=encounter.status,
        visit_at=encounter.visit_at,
        chief_complaint=encounter.chief_complaint,
        diagnosis=encounter.diagnosis,
        notes=encounter.notes,
        temperature_c=encounter.temperature_c,
        heart_rate=encounter.heart_rate,
        blood_pressure=encounter.blood_pressure,
        respiratory_rate=encounter.respiratory_rate,
        spo2=encounter.spo2,
    )


@router.get("", response_model=PaginatedEncounters)
def list_encounters(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    encounter_type: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedEncounters:
    stmt = select(Encounter).options(
        selectinload(Encounter.patient),
        selectinload(Encounter.clinician),
        selectinload(Encounter.department),
    )
    if patient_id:
        stmt = stmt.where(Encounter.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(Encounter.status == status_filter)
    if encounter_type:
        stmt = stmt.where(Encounter.encounter_type == encounter_type)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Encounter.visit_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(e) for e in db.scalars(stmt)]
    return PaginatedEncounters(items=items, total=total, page=page, page_size=page_size)


@router.get("/{encounter_id}", response_model=EncounterRead)
def get_encounter(
    encounter_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> EncounterRead:
    encounter = db.get(
        Encounter,
        encounter_id,
        options=[
            selectinload(Encounter.patient),
            selectinload(Encounter.clinician),
            selectinload(Encounter.department),
        ],
    )
    if not encounter:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Encounter not found")
    return _to_read(encounter)
