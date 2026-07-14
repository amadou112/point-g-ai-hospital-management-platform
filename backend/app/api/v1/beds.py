import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.bed import Bed
from app.models.room import Room
from app.models.user import User
from app.schemas.bed import BedRead
from app.services.bed import bed_to_read

router = APIRouter(prefix="/beds", tags=["beds"])


@router.get("", response_model=list[BedRead])
def list_beds(
    department_id: uuid.UUID | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[BedRead]:
    stmt = select(Bed).options(
        joinedload(Bed.room).joinedload(Room.department),
        joinedload(Bed.current_patient),
    )
    if status_filter:
        stmt = stmt.where(Bed.status == status_filter)

    beds = list(db.scalars(stmt))
    if department_id:
        beds = [bed for bed in beds if bed.room.department_id == department_id]

    beds.sort(key=lambda bed: (bed.room.room_number, bed.bed_number))
    return [bed_to_read(bed) for bed in beds]


@router.get("/{bed_id}", response_model=BedRead)
def get_bed(
    bed_id: uuid.UUID,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
) -> BedRead:
    bed = db.get(
        Bed,
        bed_id,
        options=[joinedload(Bed.room).joinedload(Room.department), joinedload(Bed.current_patient)],
    )
    if not bed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bed not found")
    return bed_to_read(bed)
