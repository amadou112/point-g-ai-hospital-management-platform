import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow

if TYPE_CHECKING:
    from app.models.employee import Employee
    from app.models.patient import Patient


class ImagingModality:
    XRAY = "xray"
    CT = "ct"
    MRI = "mri"
    ULTRASOUND = "ultrasound"


class ImagingOrderStatus:
    ORDERED = "ordered"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class ImagingOrder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "imaging_orders"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ordered_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL")
    )

    modality: Mapped[str] = mapped_column(String(20), nullable=False)
    body_part: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default=ImagingOrderStatus.ORDERED, nullable=False, index=True
    )
    ordered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    report_summary: Mapped[str | None] = mapped_column(String(1000))

    patient: Mapped["Patient"] = relationship()
    ordered_by: Mapped["Employee | None"] = relationship()
