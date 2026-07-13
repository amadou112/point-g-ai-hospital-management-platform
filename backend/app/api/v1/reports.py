from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.bed import Bed, BedStatus
from app.models.department import Department
from app.models.employee import Employee
from app.models.patient import Patient
from app.models.user import User
from app.schemas.dashboard import ExecutiveSummary

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/executive-summary", response_model=ExecutiveSummary)
def get_executive_summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> ExecutiveSummary:
    total_patients = db.scalar(select(func.count()).select_from(Patient)) or 0
    today = date.today()
    registered_today = db.scalar(
        select(func.count()).select_from(Patient).where(func.date(Patient.created_at) == today)
    ) or 0
    total_employees = db.scalar(select(func.count()).select_from(Employee)) or 0
    total_departments = db.scalar(select(func.count()).select_from(Department)) or 0

    beds_total = db.scalar(select(func.count()).select_from(Bed)) or 0
    beds_occupied = db.scalar(
        select(func.count()).select_from(Bed).where(Bed.status == BedStatus.OCCUPIED)
    ) or 0
    beds_available = db.scalar(
        select(func.count()).select_from(Bed).where(Bed.status == BedStatus.AVAILABLE)
    ) or 0

    occupancy_rate = (beds_occupied / beds_total) if beds_total else 0.0

    return ExecutiveSummary(
        patients_registered_today=registered_today,
        current_inpatients=beds_occupied,
        total_patients=total_patients,
        total_employees=total_employees,
        total_departments=total_departments,
        beds_total=beds_total,
        beds_occupied=beds_occupied,
        beds_available=beds_available,
        bed_occupancy_rate=round(occupancy_rate, 4),
        generated_at=datetime.now(timezone.utc),
    )
