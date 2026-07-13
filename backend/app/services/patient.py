import uuid
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.patient import Patient


def generate_patient_number() -> str:
    return f"PG-{uuid.uuid4().hex[:8].upper()}"


def find_duplicate_candidates(
    db: Session, *, first_name: str, last_name: str, date_of_birth: date
) -> list[Patient]:
    stmt = select(Patient).where(
        func.lower(Patient.first_name) == first_name.strip().lower(),
        func.lower(Patient.last_name) == last_name.strip().lower(),
        Patient.date_of_birth == date_of_birth,
    )
    return list(db.scalars(stmt))
