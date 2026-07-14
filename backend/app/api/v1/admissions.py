import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import require_permissions
from app.db.session import get_db
from app.models.admission import Admission
from app.models.bed import Bed
from app.models.user import User
from app.schemas.admission import (
    AdmissionCreate,
    AdmissionRead,
    DischargeRequest,
    PaginatedAdmissions,
    TransferRequest,
)
from app.services.admission import admission_to_read, admit_patient, discharge_admission, transfer_admission
from app.services.audit import record_audit_event

router = APIRouter(prefix="/admissions", tags=["admissions"])

_LOAD_OPTIONS = [
    joinedload(Admission.patient),
    joinedload(Admission.department),
    joinedload(Admission.bed).joinedload(Bed.room),
]


def _get_admission_or_404(db: Session, admission_id: uuid.UUID) -> Admission:
    admission = db.get(Admission, admission_id, options=_LOAD_OPTIONS)
    if not admission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admission not found")
    return admission


@router.get("", response_model=PaginatedAdmissions)
def list_admissions(
    status_filter: str | None = Query(default=None, alias="status"),
    department_id: uuid.UUID | None = Query(default=None),
    patient_id: uuid.UUID | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("beds:manage")),
) -> PaginatedAdmissions:
    stmt = select(Admission)
    if status_filter:
        stmt = stmt.where(Admission.status == status_filter)
    if department_id:
        stmt = stmt.where(Admission.department_id == department_id)
    if patient_id:
        stmt = stmt.where(Admission.patient_id == patient_id)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

    stmt = (
        stmt.options(*_LOAD_OPTIONS)
        .order_by(Admission.admitted_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = [admission_to_read(admission) for admission in db.scalars(stmt)]

    return PaginatedAdmissions(items=items, total=total, page=page, page_size=page_size)


@router.post("", response_model=AdmissionRead, status_code=status.HTTP_201_CREATED)
def create_admission(
    payload: AdmissionCreate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions("beds:manage")),
) -> AdmissionRead:
    admission = admit_patient(
        db, patient_id=payload.patient_id, bed_id=payload.bed_id, reason=payload.reason
    )
    admission = _get_admission_or_404(db, admission.id)

    record_audit_event(
        db,
        user_id=user.id,
        action="patient_admitted",
        entity_type="admission",
        entity_id=str(admission.id),
        context={"patient_id": str(payload.patient_id), "bed_id": str(payload.bed_id)},
        ip_address=request.client.host if request.client else None,
    )
    return admission_to_read(admission)


@router.get("/{admission_id}", response_model=AdmissionRead)
def get_admission(
    admission_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions("beds:manage")),
) -> AdmissionRead:
    admission = _get_admission_or_404(db, admission_id)
    return admission_to_read(admission)


@router.post("/{admission_id}/transfer", response_model=AdmissionRead)
def transfer(
    admission_id: uuid.UUID,
    payload: TransferRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions("beds:manage")),
) -> AdmissionRead:
    admission = _get_admission_or_404(db, admission_id)
    old_bed_id = admission.bed_id
    admission = transfer_admission(db, admission=admission, new_bed_id=payload.bed_id)
    admission = _get_admission_or_404(db, admission.id)

    record_audit_event(
        db,
        user_id=user.id,
        action="patient_transferred",
        entity_type="admission",
        entity_id=str(admission.id),
        context={"from_bed_id": str(old_bed_id), "to_bed_id": str(payload.bed_id)},
        ip_address=request.client.host if request.client else None,
    )
    return admission_to_read(admission)


@router.post("/{admission_id}/discharge", response_model=AdmissionRead)
def discharge(
    admission_id: uuid.UUID,
    payload: DischargeRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(require_permissions("beds:manage")),
) -> AdmissionRead:
    admission = _get_admission_or_404(db, admission_id)
    admission = discharge_admission(db, admission=admission, discharge_notes=payload.discharge_notes)
    admission = _get_admission_or_404(db, admission.id)

    record_audit_event(
        db,
        user_id=user.id,
        action="patient_discharged",
        entity_type="admission",
        entity_id=str(admission.id),
        ip_address=request.client.host if request.client else None,
    )
    return admission_to_read(admission)
