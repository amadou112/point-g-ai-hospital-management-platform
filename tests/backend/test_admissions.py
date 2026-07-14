from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.bed import Bed, BedStatus
from app.models.patient import Patient


def test_list_beds_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/v1/beds")
    assert response.status_code == 401


def test_list_beds_returns_room_and_department_info(
    authenticated_client: TestClient, available_bed: Bed
) -> None:
    response = authenticated_client.get("/api/v1/beds")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["bed_number"] == available_bed.bed_number
    assert body[0]["room_number"] == "EMG-101"
    assert body[0]["department_name"] == "Emergency Department"
    assert body[0]["current_patient"] is None


def test_admit_patient_requires_beds_manage_permission(
    view_only_client: TestClient, patient: Patient, available_bed: Bed
) -> None:
    response = view_only_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    )
    assert response.status_code == 403


def test_admit_patient_success(
    nurse_client: TestClient, patient: Patient, available_bed: Bed, db_session: Session
) -> None:
    response = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "admitted"
    assert body["reason"] == "Fever"
    assert body["patient"]["id"] == str(patient.id)
    assert body["bed"]["id"] == str(available_bed.id)

    db_session.refresh(available_bed)
    assert available_bed.status == BedStatus.OCCUPIED
    assert available_bed.current_patient_id == patient.id


def test_admit_patient_unavailable_bed_returns_409(
    nurse_client: TestClient, patient: Patient, available_bed: Bed, db_session: Session
) -> None:
    available_bed.status = BedStatus.MAINTENANCE
    db_session.commit()

    response = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    )
    assert response.status_code == 409


def test_admit_patient_unknown_patient_returns_404(
    nurse_client: TestClient, available_bed: Bed
) -> None:
    response = nurse_client.post(
        "/api/v1/admissions",
        json={
            "patient_id": "00000000-0000-0000-0000-000000000000",
            "bed_id": str(available_bed.id),
            "reason": "Fever",
        },
    )
    assert response.status_code == 404


def test_admit_patient_already_admitted_returns_409(
    nurse_client: TestClient,
    patient: Patient,
    available_bed: Bed,
    another_available_bed: Bed,
) -> None:
    first = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    )
    assert first.status_code == 201

    second = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(another_available_bed.id), "reason": "Cough"},
    )
    assert second.status_code == 409


def test_transfer_admission_moves_patient_between_beds(
    nurse_client: TestClient,
    patient: Patient,
    available_bed: Bed,
    another_available_bed: Bed,
    db_session: Session,
) -> None:
    created = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    ).json()

    response = nurse_client.post(
        f"/api/v1/admissions/{created['id']}/transfer",
        json={"bed_id": str(another_available_bed.id)},
    )
    assert response.status_code == 200
    assert response.json()["bed"]["id"] == str(another_available_bed.id)

    db_session.refresh(available_bed)
    db_session.refresh(another_available_bed)
    assert available_bed.status == BedStatus.AVAILABLE
    assert available_bed.current_patient_id is None
    assert another_available_bed.status == BedStatus.OCCUPIED
    assert another_available_bed.current_patient_id == patient.id


def test_transfer_to_unavailable_bed_returns_409(
    nurse_client: TestClient,
    patient: Patient,
    available_bed: Bed,
    another_available_bed: Bed,
    db_session: Session,
) -> None:
    created = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    ).json()

    another_available_bed.status = BedStatus.CLEANING
    db_session.commit()

    response = nurse_client.post(
        f"/api/v1/admissions/{created['id']}/transfer",
        json={"bed_id": str(another_available_bed.id)},
    )
    assert response.status_code == 409


def test_discharge_admission_frees_bed(
    nurse_client: TestClient, patient: Patient, available_bed: Bed, db_session: Session
) -> None:
    created = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    ).json()

    response = nurse_client.post(
        f"/api/v1/admissions/{created['id']}/discharge",
        json={"discharge_notes": "Recovered well"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "discharged"
    assert body["discharge_notes"] == "Recovered well"
    assert body["discharged_at"] is not None

    db_session.refresh(available_bed)
    assert available_bed.status == BedStatus.AVAILABLE
    assert available_bed.current_patient_id is None


def test_discharge_already_discharged_returns_409(
    nurse_client: TestClient, patient: Patient, available_bed: Bed
) -> None:
    created = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    ).json()
    nurse_client.post(f"/api/v1/admissions/{created['id']}/discharge", json={})

    response = nurse_client.post(f"/api/v1/admissions/{created['id']}/discharge", json={})
    assert response.status_code == 409


def test_list_admissions_filters_by_status(
    nurse_client: TestClient, patient: Patient, available_bed: Bed
) -> None:
    created = nurse_client.post(
        "/api/v1/admissions",
        json={"patient_id": str(patient.id), "bed_id": str(available_bed.id), "reason": "Fever"},
    ).json()
    nurse_client.post(f"/api/v1/admissions/{created['id']}/discharge", json={})

    admitted = nurse_client.get("/api/v1/admissions", params={"status": "admitted"})
    assert admitted.json()["total"] == 0

    discharged = nurse_client.get("/api/v1/admissions", params={"status": "discharged"})
    assert discharged.json()["total"] == 1
