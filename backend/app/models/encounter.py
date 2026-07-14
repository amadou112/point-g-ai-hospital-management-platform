import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.employee import Employee
    from app.models.patient import Patient


class EncounterType:
    OUTPATIENT = "outpatient"
    INPATIENT = "inpatient"
    EMERGENCY = "emergency"
    TELEMEDICINE = "telemedicine"


class EncounterStatus:
    OPEN = "open"
    CLOSED = "closed"


class Encounter(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "encounters"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    clinician_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL")
    )
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL")
    )

    encounter_type: Mapped[str] = mapped_column(String(20), default=EncounterType.OUTPATIENT, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=EncounterStatus.OPEN, nullable=False, index=True)
    visit_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    chief_complaint: Mapped[str] = mapped_column(String(500), nullable=False)
    diagnosis: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(String(2000))

    temperature_c: Mapped[float | None] = mapped_column(Float)
    heart_rate: Mapped[int | None] = mapped_column(Integer)
    blood_pressure: Mapped[str | None] = mapped_column(String(20))
    respiratory_rate: Mapped[int | None] = mapped_column(Integer)
    spo2: Mapped[int | None] = mapped_column(Integer)

    patient: Mapped["Patient"] = relationship()
    clinician: Mapped["Employee | None"] = relationship()
    department: Mapped["Department | None"] = relationship()
