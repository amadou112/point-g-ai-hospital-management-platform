import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.bed import Bed
    from app.models.department import Department
    from app.models.patient import Patient


class AdmissionStatus:
    ADMITTED = "admitted"
    DISCHARGED = "discharged"


class Admission(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "admissions"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    department_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False
    )
    bed_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("beds.id", ondelete="RESTRICT"), nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), default=AdmissionStatus.ADMITTED, nullable=False, index=True
    )
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    admitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    discharged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    discharge_notes: Mapped[str | None] = mapped_column(String(1000))

    patient: Mapped["Patient"] = relationship()
    department: Mapped["Department"] = relationship()
    bed: Mapped["Bed"] = relationship()
