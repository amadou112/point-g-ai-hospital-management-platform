from datetime import date, datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.admission import Admission
from app.models.bed import Bed, BedStatus
from app.models.department import Department
from app.models.employee import Employee
from app.models.invoice import Invoice, InvoiceStatus
from app.models.patient import Patient
from app.models.room import Room
from app.models.user import User
from app.schemas.dashboard import ExecutiveSummary
from app.schemas.reports import AdmissionsTrendPoint, DepartmentOccupancy, FinancialSummary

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


@router.get("/department-occupancy", response_model=list[DepartmentOccupancy])
def get_department_occupancy(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[DepartmentOccupancy]:
    rows = db.execute(
        select(
            Department.id,
            Department.name,
            func.count(Bed.id).label("beds_total"),
            func.count(Bed.id).filter(Bed.status == BedStatus.OCCUPIED).label("beds_occupied"),
        )
        .select_from(Department)
        .join(Room, Room.department_id == Department.id)
        .join(Bed, Bed.room_id == Room.id)
        .group_by(Department.id, Department.name)
        .order_by(Department.name.asc())
    ).all()

    return [
        DepartmentOccupancy(
            department_id=str(row.id),
            department_name=row.name,
            beds_total=row.beds_total,
            beds_occupied=row.beds_occupied,
            occupancy_rate=round(row.beds_occupied / row.beds_total, 4) if row.beds_total else 0.0,
        )
        for row in rows
    ]


@router.get("/admissions-trend", response_model=list[AdmissionsTrendPoint])
def get_admissions_trend(
    days: int = 14,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[AdmissionsTrendPoint]:
    today = date.today()
    start = today - timedelta(days=days - 1)

    admitted_rows: dict[date, int] = dict(
        db.execute(
            select(func.date(Admission.admitted_at), func.count())
            .where(func.date(Admission.admitted_at) >= start)
            .group_by(func.date(Admission.admitted_at))
        ).all()  # type: ignore[arg-type]
    )
    discharged_rows: dict[date, int] = dict(
        db.execute(
            select(func.date(Admission.discharged_at), func.count())
            .where(Admission.discharged_at.is_not(None), func.date(Admission.discharged_at) >= start)
            .group_by(func.date(Admission.discharged_at))
        ).all()  # type: ignore[arg-type]
    )

    points: list[AdmissionsTrendPoint] = []
    for offset in range(days):
        day = start + timedelta(days=offset)
        points.append(
            AdmissionsTrendPoint(
                day=day,
                admissions=admitted_rows.get(day, 0),
                discharges=discharged_rows.get(day, 0),
            )
        )
    return points


@router.get("/financial-summary", response_model=FinancialSummary)
def get_financial_summary(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> FinancialSummary:
    total_invoiced = db.scalar(select(func.coalesce(func.sum(Invoice.amount), 0.0))) or 0.0
    total_paid = db.scalar(
        select(func.coalesce(func.sum(Invoice.amount), 0.0)).where(Invoice.status == InvoiceStatus.PAID)
    ) or 0.0
    total_pending = db.scalar(
        select(func.coalesce(func.sum(Invoice.amount), 0.0)).where(Invoice.status == InvoiceStatus.PENDING)
    ) or 0.0
    total_overdue = db.scalar(
        select(func.coalesce(func.sum(Invoice.amount), 0.0)).where(Invoice.status == InvoiceStatus.OVERDUE)
    ) or 0.0

    by_category: dict[str, float] = dict(
        db.execute(
            select(Invoice.category, func.coalesce(func.sum(Invoice.amount), 0.0)).group_by(Invoice.category)
        ).all()  # type: ignore[arg-type]
    )

    return FinancialSummary(
        total_invoiced=round(total_invoiced, 2),
        total_paid=round(total_paid, 2),
        total_pending=round(total_pending, 2),
        total_overdue=round(total_overdue, 2),
        by_category={k: round(v, 2) for k, v in by_category.items()},
    )
