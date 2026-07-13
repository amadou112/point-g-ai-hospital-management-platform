from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.bed import Bed, BedStatus
from app.models.patient import Gender, Patient
from app.models.room import Room


def test_executive_summary_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/v1/reports/executive-summary")
    assert response.status_code == 401


def test_executive_summary_reflects_seeded_data(
    authenticated_client: TestClient,
    db_session: Session,
    department,
) -> None:
    room = Room(room_number="EMG-001", building="Main", floor="1", department=department)
    db_session.add(room)
    db_session.flush()

    db_session.add_all(
        [
            Bed(bed_number="EMG-001-B1", status=BedStatus.OCCUPIED, room=room),
            Bed(bed_number="EMG-001-B2", status=BedStatus.AVAILABLE, room=room),
        ]
    )
    db_session.add(
        Patient(
            patient_number="PG-TEST0001",
            first_name="Aissata",
            last_name="Traore",
            date_of_birth=date(1990, 1, 1),
            gender=Gender.FEMALE,
        )
    )
    db_session.flush()

    response = authenticated_client.get("/api/v1/reports/executive-summary")
    assert response.status_code == 200

    body = response.json()
    assert body["total_patients"] == 1
    assert body["beds_total"] == 2
    assert body["beds_occupied"] == 1
    assert body["beds_available"] == 1
    assert body["bed_occupancy_rate"] == 0.5
