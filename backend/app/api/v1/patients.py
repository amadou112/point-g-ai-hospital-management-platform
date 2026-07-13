import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.api.deps import require_permissions
from app.db.session import get_db
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import (
    PaginatedPatients,
    PatientCreate,
    PatientListItem,
    PatientRead,
    PatientUpdate,
)
from app.services.audit import record_audit_event
from app.services.patient import find_duplicate_candidates, generate_patient_number

router = APIRouter(prefix="/patients", tags=["patients"])


@router.get("", response_model=PaginatedPatients)
def list_patients(
    search: str | None = Query(default=None, description="Matches name, patient number, or phone"),
    date_of_birth: date | None = Query(default=None),
    gender: str | None = Query(default=None, pattern="^(male|female|other)$"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("patients:view")),
) -> PaginatedPatients:
    stmt = select(Patient)

    if search:
        pattern = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Patient.first_name.ilike(pattern),
                Patient.last_name.ilike(pattern),
                Patient.patient_number.ilike(pattern),
                Patient.phone.ilike(pattern),
            )
        )
    if date_of_birth:
        stmt = stmt.where(Patient.date_of_birth == date_of_birth)
    if gender:
        stmt = stmt.where(Patient.gender == gender)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    stmt = stmt.order_by(Patient.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [PatientListItem.model_validate(patient) for patient in db.scalars(stmt)]

    return PaginatedPatients(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
def create_patient(
    payload: PatientCreate,
    request: Request,
    force: bool = Query(default=False, description="Bypass duplicate-detection warning"),
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions("patients:manage")),
) -> Patient:
    if not force:
        duplicates = find_duplicate_candidates(
            db,
            first_name=payload.first_name,
            last_name=payload.last_name,
            date_of_birth=payload.date_of_birth,
        )
        if duplicates:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "message": "Possible duplicate patient found",
                    "candidates": [
                        {
                            "id": str(candidate.id),
                            "patient_number": candidate.patient_number,
                            "first_name": candidate.first_name,
                            "last_name": candidate.last_name,
                        }
                        for candidate in duplicates
                    ],
                },
            )

    patient = Patient(patient_number=generate_patient_number(), **payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)

    record_audit_event(
        db,
        user_id=user.id,
        action="patient_created",
        entity_type="patient",
        entity_id=str(patient.id),
        ip_address=request.client.host if request.client else None,
    )

    return patient


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("patients:view")),
) -> Patient:
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")
    return patient


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: uuid.UUID,
    payload: PatientUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions("patients:manage")),
) -> Patient:
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(patient, field, value)

    db.commit()
    db.refresh(patient)

    record_audit_event(
        db,
        user_id=user.id,
        action="patient_updated",
        entity_type="patient",
        entity_id=str(patient.id),
        context={"fields": list(updates.keys())},
        ip_address=request.client.host if request.client else None,
    )

    return patient
