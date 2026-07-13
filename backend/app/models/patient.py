from datetime import date

from sqlalchemy import Date, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base_class import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Gender:
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class InsuranceCategory:
    CASH = "cash"
    INSURANCE = "insurance"
    GOVERNMENT = "government"
    CHARITY = "charity"


class Patient(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "patients"

    patient_number: Mapped[str] = mapped_column(String(30), unique=True, nullable=False, index=True)
    first_name: Mapped[str] = mapped_column(String(150), nullable=False)
    last_name: Mapped[str] = mapped_column(String(150), nullable=False)
    date_of_birth: Mapped[date] = mapped_column(Date, nullable=False)
    gender: Mapped[str] = mapped_column(String(10), nullable=False)
    phone: Mapped[str | None] = mapped_column(String(30))
    region: Mapped[str | None] = mapped_column(String(100))
    address: Mapped[str | None] = mapped_column(String(500))
    insurance_category: Mapped[str] = mapped_column(
        String(20), default=InsuranceCategory.CASH, nullable=False
    )
    photo_placeholder_url: Mapped[str | None] = mapped_column(String(500))
    biometric_placeholder: Mapped[str | None] = mapped_column(String(255))
