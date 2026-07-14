"""Smoke tests for the read-only Phase 2 breadth modules (clinical through administration).

Each new router follows the same shape (paginated list + detail, gated behind
get_current_user). These tests exist to catch wiring mistakes -- typos in
relationship names, wrong response_model fields -- not to exercise business
rules, since these endpoints are intentionally read-only for this pass.
"""

from datetime import datetime, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.ambulance import Ambulance
from app.models.appointment import Appointment
from app.models.disease_case import DiseaseCase
from app.models.document import Document
from app.models.emergency_case import EmergencyCase
from app.models.encounter import Encounter
from app.models.equipment import Equipment
from app.models.imaging_order import ImagingOrder
from app.models.inventory_item import InventoryItem
from app.models.invoice import Invoice
from app.models.lab_order import LabOrder
from app.models.maintenance_request import MaintenanceRequest
from app.models.medication import Medication
from app.models.purchase_order import PurchaseOrder
from app.models.surgery import Surgery
from app.models.patient import Patient


def test_clinical_encounters_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(Encounter(patient_id=patient.id, chief_complaint="Fever"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/clinical/encounters")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_appointments_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(
        Appointment(patient_id=patient.id, scheduled_at=datetime.now(timezone.utc), reason="Checkup")
    )
    db_session.flush()

    response = authenticated_client.get("/api/v1/appointments")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_emergency_cases_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(EmergencyCase(patient_id=patient.id, triage_level=3, chief_complaint="Chest pain"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/emergency/cases")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_pharmacy_medications_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(Medication(name="Paracetamol", category="Analgesic", unit="tablet"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/pharmacy/medications")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_laboratory_orders_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(LabOrder(patient_id=patient.id, test_name="Malaria RDT"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/laboratory/orders")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_radiology_orders_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(ImagingOrder(patient_id=patient.id, modality="xray", body_part="Chest"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/radiology/orders")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_surgery_cases_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(
        Surgery(
            patient_id=patient.id,
            procedure_name="Appendectomy",
            operating_room="OR-1",
            scheduled_at=datetime.now(timezone.utc),
        )
    )
    db_session.flush()

    response = authenticated_client.get("/api/v1/surgery/cases")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_staff_employees_list(authenticated_client: TestClient) -> None:
    # The test_user fixture already creates one employee.
    response = authenticated_client.get("/api/v1/staff/employees")
    assert response.status_code == 200
    assert response.json()["total"] >= 1


def test_inventory_items_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(
        InventoryItem(name="Surgical gloves", category="Consumables", sku="INV-TEST-1", unit="box")
    )
    db_session.flush()

    response = authenticated_client.get("/api/v1/inventory/items")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_procurement_orders_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(PurchaseOrder(order_number="PO-TEST-1", vendor_name="Test Vendor"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/procurement/orders")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_equipment_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(Equipment(name="ECG machine", category="Monitoring", serial_number="EQ-TEST-1"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/equipment")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_facilities_requests_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(MaintenanceRequest(location="Ward 3", issue_description="Broken light"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/facilities/requests")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_ambulances_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(Ambulance(vehicle_number="AMB-TEST-1"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/ambulances")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_finance_invoices_list(authenticated_client: TestClient, db_session: Session, patient: Patient) -> None:
    db_session.add(Invoice(patient_id=patient.id, invoice_number="INV-TEST-1", amount=1000.0))
    db_session.flush()

    response = authenticated_client.get("/api/v1/finance/invoices")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_public_health_cases_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(DiseaseCase(condition_name="Malaria"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/public-health/cases")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_documents_list(authenticated_client: TestClient, db_session: Session) -> None:
    db_session.add(Document(title="Discharge summary", file_type="pdf"))
    db_session.flush()

    response = authenticated_client.get("/api/v1/documents")
    assert response.status_code == 200
    assert response.json()["total"] == 1


def test_ai_insights_returns_ok(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/ai/insights")
    assert response.status_code == 200
    assert "insights" in response.json()


def test_admin_users_requires_admin_permission(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/admin/users")
    assert response.status_code == 403


def test_reports_department_occupancy(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/reports/department-occupancy")
    assert response.status_code == 200


def test_reports_admissions_trend(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/reports/admissions-trend")
    assert response.status_code == 200


def test_reports_financial_summary(authenticated_client: TestClient) -> None:
    response = authenticated_client.get("/api/v1/reports/financial-summary")
    assert response.status_code == 200
