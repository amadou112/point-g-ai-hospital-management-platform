from app.models.bed import Bed
from app.schemas.bed import BedPatientSummary, BedRead


def bed_to_read(bed: Bed) -> BedRead:
    room = bed.room
    department = room.department if room else None
    current_patient = None
    if bed.current_patient_id and bed.current_patient:
        current_patient = BedPatientSummary.model_validate(bed.current_patient)

    return BedRead(
        id=bed.id,
        bed_number=bed.bed_number,
        status=bed.status,
        room_id=room.id,
        room_number=room.room_number,
        building=room.building,
        floor=room.floor,
        room_type=room.room_type,
        department_id=department.id if department else None,
        department_name=department.name if department else None,
        current_patient=current_patient,
    )
