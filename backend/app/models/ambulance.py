import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.employee import Employee


class AmbulanceStatus:
    AVAILABLE = "available"
    DISPATCHED = "dispatched"
    MAINTENANCE = "maintenance"


class Ambulance(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "ambulances"

    vehicle_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default=AmbulanceStatus.AVAILABLE, nullable=False, index=True)
    current_location: Mapped[str | None] = mapped_column(String(150))
    driver_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id", ondelete="SET NULL")
    )
    last_dispatch_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    driver: Mapped["Employee | None"] = relationship()
