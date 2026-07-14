import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.patient import Patient


class DiseaseCaseStatus:
    ACTIVE = "active"
    RECOVERED = "recovered"
    DECEASED = "deceased"


class DiseaseCaseSeverity:
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"


class DiseaseCase(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "disease_cases"

    condition_name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL")
    )
    patient_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="SET NULL")
    )
    reported_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=DiseaseCaseStatus.ACTIVE, nullable=False, index=True)
    severity: Mapped[str] = mapped_column(String(20), default=DiseaseCaseSeverity.MODERATE, nullable=False)

    department: Mapped["Department | None"] = relationship()
    patient: Mapped["Patient | None"] = relationship()
