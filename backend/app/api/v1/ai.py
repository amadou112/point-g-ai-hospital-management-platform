from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.bed import Bed, BedStatus
from app.models.department import Department
from app.models.invoice import Invoice, InvoiceStatus
from app.models.lab_order import LabOrder, LabOrderStatus
from app.models.maintenance_request import MaintenanceRequest, MaintenanceStatus
from app.models.medication import Medication
from app.models.room import Room
from app.models.user import User
from app.schemas.ai import AIInsight, AIInsightsResponse

router = APIRouter(prefix="/ai", tags=["ai"])


@router.get("/insights", response_model=AIInsightsResponse)
def get_ai_insights(
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> AIInsightsResponse:
    insights: list[AIInsight] = []

    dept_rows = db.execute(
        select(
            Department.name,
            func.count(Bed.id).label("total"),
            func.count(Bed.id).filter(Bed.status == BedStatus.OCCUPIED).label("occupied"),
        )
        .select_from(Department)
        .join(Room, Room.department_id == Department.id)
        .join(Bed, Bed.room_id == Room.id)
        .group_by(Department.name)
    ).all()
    busiest = max(
        (row for row in dept_rows if row.total),
        key=lambda row: row.occupied / row.total,
        default=None,
    )
    if busiest:
        rate = round(100 * busiest.occupied / busiest.total)
        severity = "critical" if rate >= 90 else "warning" if rate >= 75 else "info"
        insights.append(
            AIInsight(
                id="busiest-department",
                severity=severity,
                title=f"{busiest.name} is at {rate}% bed occupancy",
                detail=f"{busiest.occupied} of {busiest.total} beds occupied — the highest occupancy rate of any department right now.",
            )
        )

    low_stock_count = db.scalar(
        select(func.count()).select_from(Medication).where(Medication.stock_quantity <= Medication.reorder_level)
    ) or 0
    if low_stock_count:
        insights.append(
            AIInsight(
                id="low-stock-medications",
                severity="warning" if low_stock_count < 5 else "critical",
                title=f"{low_stock_count} medication(s) at or below reorder level",
                detail="Pharmacy stock has fallen to or below the configured reorder threshold for these items.",
            )
        )

    stale_cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    stale_lab_orders = db.scalar(
        select(func.count())
        .select_from(LabOrder)
        .where(LabOrder.status != LabOrderStatus.COMPLETED, LabOrder.ordered_at <= stale_cutoff)
    ) or 0
    if stale_lab_orders:
        insights.append(
            AIInsight(
                id="stale-lab-orders",
                severity="warning",
                title=f"{stale_lab_orders} lab order(s) pending more than 24 hours",
                detail="These orders were placed over a day ago and have not been marked completed.",
            )
        )

    open_maintenance = db.scalar(
        select(func.count())
        .select_from(MaintenanceRequest)
        .where(MaintenanceRequest.status != MaintenanceStatus.RESOLVED)
    ) or 0
    if open_maintenance:
        insights.append(
            AIInsight(
                id="open-maintenance-requests",
                severity="info",
                title=f"{open_maintenance} open facilities maintenance request(s)",
                detail="Unresolved maintenance tickets across all hospital departments.",
            )
        )

    overdue_total = db.scalar(
        select(func.coalesce(func.sum(Invoice.amount), 0.0)).where(Invoice.status == InvoiceStatus.OVERDUE)
    ) or 0.0
    if overdue_total:
        insights.append(
            AIInsight(
                id="overdue-invoices",
                severity="warning",
                title=f"{overdue_total:,.0f} XOF in overdue invoices",
                detail="Total outstanding value of invoices past their due date.",
            )
        )

    if not insights:
        insights.append(
            AIInsight(
                id="all-clear",
                severity="info",
                title="No notable issues detected",
                detail="Bed occupancy, pharmacy stock, lab turnaround, maintenance, and billing all look nominal.",
            )
        )

    return AIInsightsResponse(insights=insights, generated_at=datetime.now(timezone.utc).isoformat())
