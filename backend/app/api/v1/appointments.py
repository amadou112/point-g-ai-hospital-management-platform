import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.appointment import Appointment
from app.models.user import User
from app.schemas.appointment import AppointmentRead, PaginatedAppointments

router = APIRouter(prefix="/appointments", tags=["appointments"])


def _to_read(appointment: Appointment) -> AppointmentRead:
    return AppointmentRead(
        id=appointment.id,
        patient_id=appointment.patient_id,
        patient_name=f"{appointment.patient.first_name} {appointment.patient.last_name}",
        provider_name=appointment.provider.full_name if appointment.provider else None,
        department_name=appointment.department.name if appointment.department else None,
        scheduled_at=appointment.scheduled_at,
        duration_minutes=appointment.duration_minutes,
        status=appointment.status,
        reason=appointment.reason,
    )


@router.get("", response_model=PaginatedAppointments)
def list_appointments(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    department_id: uuid.UUID | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedAppointments:
    stmt = select(Appointment).options(
        selectinload(Appointment.patient),
        selectinload(Appointment.provider),
        selectinload(Appointment.department),
    )
    if patient_id:
        stmt = stmt.where(Appointment.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(Appointment.status == status_filter)
    if department_id:
        stmt = stmt.where(Appointment.department_id == department_id)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Appointment.scheduled_at.asc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(a) for a in db.scalars(stmt)]
    return PaginatedAppointments(items=items, total=total, page=page, page_size=page_size)


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(
    appointment_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> AppointmentRead:
    appointment = db.get(
        Appointment,
        appointment_id,
        options=[
            selectinload(Appointment.patient),
            selectinload(Appointment.provider),
            selectinload(Appointment.department),
        ],
    )
    if not appointment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    return _to_read(appointment)
