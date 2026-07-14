import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentRead, PaginatedDocuments

router = APIRouter(prefix="/documents", tags=["documents"])


def _to_read(document: Document) -> DocumentRead:
    return DocumentRead(
        id=document.id,
        title=document.title,
        category=document.category,
        patient_name=(
            f"{document.patient.first_name} {document.patient.last_name}" if document.patient else None
        ),
        uploaded_by_name=document.uploaded_by.full_name if document.uploaded_by else None,
        file_type=document.file_type,
        uploaded_at=document.uploaded_at,
    )


@router.get("", response_model=PaginatedDocuments)
def list_documents(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedDocuments:
    stmt = select(Document).options(selectinload(Document.patient), selectinload(Document.uploaded_by))
    if category:
        stmt = stmt.where(Document.category == category)
    if search:
        stmt = stmt.where(Document.title.ilike(f"%{search.strip()}%"))

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(Document.uploaded_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(d) for d in db.scalars(stmt)]
    return PaginatedDocuments(items=items, total=total, page=page, page_size=page_size)


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> DocumentRead:
    document = db.get(
        Document, document_id, options=[selectinload(Document.patient), selectinload(Document.uploaded_by)]
    )
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return _to_read(document)
