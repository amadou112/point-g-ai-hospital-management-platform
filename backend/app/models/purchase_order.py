from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin, utcnow


class PurchaseOrderStatus:
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    RECEIVED = "received"
    CANCELLED = "cancelled"


class PurchaseOrder(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "purchase_orders"

    order_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    vendor_name: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default=PurchaseOrderStatus.DRAFT, nullable=False, index=True
    )
    total_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    ordered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    expected_delivery_at: Mapped[date | None] = mapped_column(Date)
