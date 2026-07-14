import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.bed import Bed
    from app.models.patient import Patient


class EmergencyCaseStatus:
    WAITING = "waiting"
    IN_TREATMENT = "in_treatment"
    ADMITTED = "admitted"
    DISCHARGED = "discharged"
    LEFT_WITHOUT_TREATMENT = "left_without_treatment"


class EmergencyCase(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "emergency_cases"

    patient_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL"), index=True
    )
    bed_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("beds.id", ondelete="SET NULL")
    )

    triage_level: Mapped[int] = mapped_column(Integer, nullable=False)
    chief_complaint: Mapped[str] = mapped_column(String(500), nullable=False)
    arrival_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(
        String(30), default=EmergencyCaseStatus.WAITING, nullable=False, index=True
    )

    patient: Mapped["Patient | None"] = relationship()
    bed: Mapped["Bed | None"] = relationship()
