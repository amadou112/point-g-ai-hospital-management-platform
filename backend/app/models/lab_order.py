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


class LabOrderStatus:
    ORDERED = "ordered"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


class LabResultFlag:
    NORMAL = "normal"
    ABNORMAL = "abnormal"
    CRITICAL = "critical"


class LabOrder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "lab_orders"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ordered_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL")
    )

    test_name: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=LabOrderStatus.ORDERED, nullable=False, index=True)
    ordered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    result_value: Mapped[str | None] = mapped_column(String(500))
    result_flag: Mapped[str | None] = mapped_column(String(20))

    patient: Mapped["Patient"] = relationship()
    ordered_by: Mapped["Employee | None"] = relationship()
