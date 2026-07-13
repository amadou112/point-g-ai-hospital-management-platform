from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog

VALID_PATIENT = {
    "first_name": "Aissata",
    "last_name": "Traore",
    "date_of_birth": "1990-05-12",
    "gender": "female",
    "phone": "+223 76 12 34 56",
    "region": "Bamako",
    "insurance_category": "cash",
}


def test_list_patients_requires_authentication(client: TestClient) -> None:
    response = client.get("/api/v1/patients")
    assert response.status_code == 401


def test_create_patient_requires_manage_permission(view_only_client: TestClient) -> None:
    response = view_only_client.post("/api/v1/patients", json=VALID_PATIENT)
    assert response.status_code == 403


def test_create_and_retrieve_patient(authenticated_client: TestClient) -> None:
    create_response = authenticated_client.post("/api/v1/patients", json=VALID_PATIENT)
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["patient_number"].startswith("PG-")
    assert created["first_name"] == "Aissata"

    get_response = authenticated_client.get(f"/api/v1/patients/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["last_name"] == "Traore"


def test_get_unknown_patient_returns_404(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/patients/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404


def test_list_patients_search_by_name(authenticated_client: TestClient) -> None:
    authenticated_client.post("/api/v1/patients", json=VALID_PATIENT)
    authenticated_client.post(
        "/api/v1/patients",
        json={**VALID_PATIENT, "first_name": "Mariam", "last_name": "Keita", "date_of_birth": "1985-01-01"},
    )

    response = authenticated_client.get("/api/v1/patients", params={"search": "Aissata"})
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["first_name"] == "Aissata"


def test_list_patients_pagination(authenticated_client: TestClient) -> None:
    for i in range(5):
        authenticated_client.post(
            "/api/v1/patients",
            json={**VALID_PATIENT, "last_name": f"Traore{i}"},
            params={"force": "true"},
        )

    response = authenticated_client.get("/api/v1/patients", params={"page": 1, "page_size": 2})
    body = response.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert body["page"] == 1
    assert body["page_size"] == 2


def test_create_duplicate_patient_is_flagged(authenticated_client: TestClient) -> None:
    first = authenticated_client.post("/api/v1/patients", json=VALID_PATIENT)
    assert first.status_code == 201

    duplicate = authenticated_client.post("/api/v1/patients", json=VALID_PATIENT)
    assert duplicate.status_code == 409
    candidates = duplicate.json()["detail"]["candidates"]
    assert len(candidates) == 1
    assert candidates[0]["patient_number"] == first.json()["patient_number"]


def test_create_duplicate_patient_forced_succeeds(authenticated_client: TestClient) -> None:
    first = authenticated_client.post("/api/v1/patients", json=VALID_PATIENT)
    assert first.status_code == 201

    forced = authenticated_client.post(
        "/api/v1/patients", json=VALID_PATIENT, params={"force": "true"}
    )
    assert forced.status_code == 201
    assert forced.json()["id"] != first.json()["id"]


def test_update_patient_records_audit_event(
    authenticated_client: TestClient, db_session: Session
) -> None:
    created = authenticated_client.post("/api/v1/patients", json=VALID_PATIENT).json()

    response = authenticated_client.patch(
        f"/api/v1/patients/{created['id']}", json={"phone": "+223 90 00 00 00"}
    )
    assert response.status_code == 200
    assert response.json()["phone"] == "+223 90 00 00 00"

    entry = db_session.scalars(
        select(AuditLog).where(AuditLog.action == "patient_updated", AuditLog.entity_id == created["id"])
    ).one_or_none()
    assert entry is not None


def test_update_unknown_patient_returns_404(authenticated_client: TestClient) -> None:
    response = authenticated_client.patch(
        "/api/v1/patients/00000000-0000-0000-0000-000000000000", json={"phone": "+223 00"}
    )
    assert response.status_code == 404
