import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.invoice import Invoice
from app.models.user import User
from app.schemas.invoice import InvoiceRead, PaginatedInvoices

router = APIRouter(prefix="/finance/invoices", tags=["finance"])


def _to_read(invoice: Invoice) -> InvoiceRead:
    return InvoiceRead(
        id=invoice.id,
        patient_id=invoice.patient_id,
        patient_name=f"{invoice.patient.first_name} {invoice.patient.last_name}",
        invoice_number=invoice.invoice_number,
        category=invoice.category,
        amount=invoice.amount,
        status=invoice.status,
        issued_at=invoice.issued_at,
        due_at=invoice.due_at,
    )


@router.get("", response_model=PaginatedInvoices)
def list_invoices(
    patient_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    category: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedInvoices:
    stmt = select(Invoice).options(selectinload(Invoice.patient))
    if patient_id:
        stmt = stmt.where(Invoice.patient_id == patient_id)
    if status_filter:
        stmt = stmt.where(Invoice.status == status_filter)
    if category:
        stmt = stmt.where(Invoice.category == category)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Invoice.issued_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(i) for i in db.scalars(stmt)]
    return PaginatedInvoices(items=items, total=total, page=page, page_size=page_size)


@router.get("/{invoice_id}", response_model=InvoiceRead)
def get_invoice(
    invoice_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> InvoiceRead:
    invoice = db.get(Invoice, invoice_id, options=[selectinload(Invoice.patient)])
    if not invoice:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found")
    return _to_read(invoice)
