import uuid
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.admission import Admission, AdmissionStatus
from app.models.bed import Bed, BedStatus
from app.models.patient import Patient
from app.schemas.admission import AdmissionBedSummary, AdmissionPatientSummary, AdmissionRead


def admission_to_read(admission: Admission) -> AdmissionRead:
    return AdmissionRead(
        id=admission.id,
        status=admission.status,
        reason=admission.reason,
        admitted_at=admission.admitted_at,
        discharged_at=admission.discharged_at,
        discharge_notes=admission.discharge_notes,
        patient=AdmissionPatientSummary.model_validate(admission.patient),
        department_id=admission.department_id,
        department_name=admission.department.name,
        bed=AdmissionBedSummary(
            id=admission.bed.id,
            bed_number=admission.bed.bed_number,
            room_number=admission.bed.room.room_number,
        ),
    )


def get_active_admission_for_patient(db: Session, patient_id: uuid.UUID) -> Admission | None:
    stmt = select(Admission).where(
        Admission.patient_id == patient_id, Admission.status == AdmissionStatus.ADMITTED
    )
    return db.scalars(stmt).one_or_none()


def admit_patient(db: Session, *, patient_id: uuid.UUID, bed_id: uuid.UUID, reason: str) -> Admission:
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Patient not found")

    if get_active_admission_for_patient(db, patient_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This patient already has an active admission",
        )

    bed = db.get(Bed, bed_id)
    if not bed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bed not found")
    if bed.status != BedStatus.AVAILABLE:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bed is not available")

    department_id = bed.room.department_id
    if not department_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Bed's room has no department assigned"
        )

    admission = Admission(
        patient_id=patient_id,
        department_id=department_id,
        bed_id=bed_id,
        reason=reason,
    )
    bed.status = BedStatus.OCCUPIED
    bed.current_patient_id = patient_id

    db.add(admission)
    db.commit()
    db.refresh(admission)
    return admission


def transfer_admission(db: Session, *, admission: Admission, new_bed_id: uuid.UUID) -> Admission:
    if admission.status != AdmissionStatus.ADMITTED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Admission is not active")

    if new_bed_id == admission.bed_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Patient is already in this bed")

    new_bed = db.get(Bed, new_bed_id)
    if not new_bed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bed not found")
    if new_bed.status != BedStatus.AVAILABLE:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bed is not available")

    old_bed = db.get(Bed, admission.bed_id)
    if old_bed:
        old_bed.status = BedStatus.AVAILABLE
        old_bed.current_patient_id = None

    new_bed.status = BedStatus.OCCUPIED
    new_bed.current_patient_id = admission.patient_id

    admission.bed_id = new_bed_id
    if new_bed.room.department_id:
        admission.department_id = new_bed.room.department_id

    db.commit()
    db.refresh(admission)
    return admission


def discharge_admission(db: Session, *, admission: Admission, discharge_notes: str | None) -> Admission:
    if admission.status != AdmissionStatus.ADMITTED:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Admission is not active")

    bed = db.get(Bed, admission.bed_id)
    if bed:
        bed.status = BedStatus.AVAILABLE
        bed.current_patient_id = None

    admission.status = AdmissionStatus.DISCHARGED
    admission.discharged_at = datetime.now(timezone.utc)
    admission.discharge_notes = discharge_notes

    db.commit()
    db.refresh(admission)
    return admission
