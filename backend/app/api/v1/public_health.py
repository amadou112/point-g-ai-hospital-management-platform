import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.disease_case import DiseaseCase
from app.models.user import User
from app.schemas.disease_case import DiseaseCaseRead, PaginatedDiseaseCases

router = APIRouter(prefix="/public-health/cases", tags=["public_health"])


def _to_read(case: DiseaseCase) -> DiseaseCaseRead:
    return DiseaseCaseRead(
        id=case.id,
        condition_name=case.condition_name,
        department_name=case.department.name if case.department else None,
        patient_id=case.patient_id,
        reported_at=case.reported_at,
        status=case.status,
        severity=case.severity,
    )


@router.get("", response_model=PaginatedDiseaseCases)
def list_disease_cases(
    condition_name: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> PaginatedDiseaseCases:
    stmt = select(DiseaseCase).options(selectinload(DiseaseCase.department))
    if condition_name:
        stmt = stmt.where(DiseaseCase.condition_name.ilike(f"%{condition_name.strip()}%"))
    if status_filter:
        stmt = stmt.where(DiseaseCase.status == status_filter)

    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    stmt = stmt.order_by(DiseaseCase.reported_at.desc()).offset((page - 1) * page_size).limit(page_size)
    items = [_to_read(c) for c in db.scalars(stmt)]
    return PaginatedDiseaseCases(items=items, total=total, page=page, page_size=page_size)


@router.get("/{case_id}", response_model=DiseaseCaseRead)
def get_disease_case(
    case_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> DiseaseCaseRead:
    case = db.get(DiseaseCase, case_id, options=[selectinload(DiseaseCase.department)])
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Disease case not found")
    return _to_read(case)
