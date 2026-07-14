"""Seed the PG-HMP database with a small synthetic Phase 1 dataset.

Creates RBAC roles/permissions, departments, rooms/beds, one demo employee
and login per core hospital role (see CLAUDE.md §3), and a batch of
synthetic Malian patients. All data is fictional — see CLAUDE.md §8.

Usage (from backend/, with the venv active):
    uv run python ../scripts/seed_database.py [--reset]
"""

from __future__ import annotations

import argparse
import random
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import delete  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.models.admission import Admission, AdmissionStatus  # noqa: E402
from app.models.ambulance import Ambulance, AmbulanceStatus  # noqa: E402
from app.models.appointment import Appointment, AppointmentStatus  # noqa: E402
from app.models.audit_log import AuditLog  # noqa: E402
from app.models.bed import Bed, BedStatus  # noqa: E402
from app.models.department import Department  # noqa: E402
from app.models.disease_case import DiseaseCase, DiseaseCaseSeverity, DiseaseCaseStatus  # noqa: E402
from app.models.document import Document, DocumentCategory  # noqa: E402
from app.models.emergency_case import EmergencyCase, EmergencyCaseStatus  # noqa: E402
from app.models.employee import Employee  # noqa: E402
from app.models.encounter import Encounter, EncounterStatus, EncounterType  # noqa: E402
from app.models.equipment import Equipment, EquipmentStatus  # noqa: E402
from app.models.imaging_order import ImagingModality, ImagingOrder, ImagingOrderStatus  # noqa: E402
from app.models.inventory_item import InventoryItem  # noqa: E402
from app.models.invoice import Invoice, InvoiceCategory, InvoiceStatus  # noqa: E402
from app.models.lab_order import LabOrder, LabOrderStatus, LabResultFlag  # noqa: E402
from app.models.maintenance_request import (  # noqa: E402
    MaintenancePriority,
    MaintenanceRequest,
    MaintenanceStatus,
)
from app.models.medication import Medication  # noqa: E402
from app.models.patient import Gender, InsuranceCategory, Patient  # noqa: E402
from app.models.purchase_order import PurchaseOrder, PurchaseOrderStatus  # noqa: E402
from app.models.rbac import Permission, Role  # noqa: E402
from app.models.room import Room, RoomType  # noqa: E402
from app.models.surgery import Surgery, SurgeryStatus  # noqa: E402
from app.models.user import User  # noqa: E402

DEMO_PASSWORD = "Demo1234!"

PERMISSION_CATALOG = [
    ("dashboard:view", "View executive dashboard"),
    ("patients:view", "View patient records"),
    ("patients:manage", "Create and update patient records"),
    ("clinical:view", "View clinical documentation"),
    ("clinical:manage", "Author clinical documentation"),
    ("appointments:manage", "Manage appointments and scheduling"),
    ("emergency:manage", "Manage emergency department workflow"),
    ("beds:manage", "Manage bed and room assignments"),
    ("pharmacy:manage", "Manage pharmacy stock and dispensing"),
    ("laboratory:manage", "Manage laboratory orders and results"),
    ("radiology:manage", "Manage radiology orders and reports"),
    ("surgery:manage", "Manage operating room scheduling"),
    ("hr:manage", "Manage staff records and scheduling"),
    ("inventory:manage", "Manage inventory and supplies"),
    ("procurement:manage", "Manage vendors and purchase orders"),
    ("equipment:manage", "Manage medical equipment and maintenance"),
    ("facilities:manage", "Manage facilities and work orders"),
    ("ambulances:manage", "Manage ambulance dispatch"),
    ("finance:manage", "Manage billing and financial records"),
    ("public_health:manage", "Manage infection prevention and public health"),
    ("documents:manage", "Manage document library"),
    ("ai:use", "Use the AI copilot and RAG assistant"),
    ("reports:view", "View operational and executive reports"),
    ("admin:manage", "Manage users, roles, and system configuration"),
]

# role name -> (description, permission codes)
ROLE_CATALOG: dict[str, tuple[str, list[str]]] = {
    "hospital_director": (
        "Hospital Director",
        ["dashboard:view", "reports:view", "ai:use", "finance:manage", "hr:manage"],
    ),
    "medical_director": (
        "Medical Director",
        ["dashboard:view", "reports:view", "ai:use", "clinical:view", "patients:view"],
    ),
    "department_head": (
        "Department Head",
        ["dashboard:view", "reports:view", "clinical:view", "hr:manage"],
    ),
    "physician": (
        "Physician",
        ["dashboard:view", "patients:view", "patients:manage", "clinical:view", "clinical:manage", "appointments:manage"],
    ),
    "nurse": (
        "Nurse",
        ["dashboard:view", "patients:view", "clinical:view", "clinical:manage", "beds:manage"],
    ),
    "pharmacist": (
        "Pharmacist",
        ["dashboard:view", "pharmacy:manage", "patients:view"],
    ),
    "laboratory_technician": (
        "Laboratory Technician",
        ["dashboard:view", "laboratory:manage", "patients:view"],
    ),
    "radiology_technician": (
        "Radiology Technician",
        ["dashboard:view", "radiology:manage", "patients:view"],
    ),
    "emergency_staff": (
        "Emergency Department Staff",
        ["dashboard:view", "emergency:manage", "patients:view", "patients:manage", "beds:manage"],
    ),
    "hr_manager": (
        "Human Resources Manager",
        ["dashboard:view", "hr:manage", "reports:view"],
    ),
    "inventory_manager": (
        "Inventory Manager",
        ["dashboard:view", "inventory:manage", "reports:view"],
    ),
    "procurement_officer": (
        "Procurement Officer",
        ["dashboard:view", "procurement:manage", "reports:view"],
    ),
    "finance_officer": (
        "Finance Officer",
        ["dashboard:view", "finance:manage", "reports:view"],
    ),
    "facility_manager": (
        "Facility Manager",
        ["dashboard:view", "facilities:manage", "reports:view"],
    ),
    "equipment_technician": (
        "Medical Equipment Technician",
        ["dashboard:view", "equipment:manage"],
    ),
    "data_analyst": (
        "Data Analyst",
        ["dashboard:view", "reports:view", "ai:use"],
    ),
    "ministry_reviewer": (
        "Ministry of Health Reviewer",
        ["dashboard:view", "reports:view"],
    ),
    "system_administrator": (
        "System Administrator",
        [code for code, _ in PERMISSION_CATALOG],
    ),
}

DEPARTMENTS = [
    ("Emergency Department", "EMG"),
    ("Internal Medicine", "MED"),
    ("General Surgery", "SUR"),
    ("Pediatrics", "PED"),
    ("Maternity and Obstetrics", "MAT"),
    ("Cardiology", "CAR"),
    ("Intensive Care Unit", "ICU"),
    ("Radiology", "RAD"),
    ("Laboratory", "LAB"),
    ("Pharmacy", "PHM"),
    ("Infectious Diseases", "INF"),
    ("Administration", "ADM"),
]

MALIAN_FIRST_NAMES = [
    "Oumar", "Mamadou", "Ibrahim", "Moussa", "Sekou", "Bakary", "Adama", "Souleymane",
    "Fatoumata", "Aïssata", "Awa", "Kadiatou", "Mariam", "Djénéba", "Assitan", "Sitan",
]
MALIAN_LAST_NAMES = [
    "Traoré", "Diarra", "Coulibaly", "Keita", "Diallo", "Sidibé", "Touré", "Konaté",
    "Cissé", "Doumbia", "Maïga", "Sangaré", "Camara", "Ballo", "Diakité", "Kouyaté",
]
MALI_REGIONS = [
    "Bamako", "Sikasso", "Ségou", "Mopti", "Koulikoro", "Kayes", "Gao", "Tombouctou", "Kidal",
]

ADMISSION_REASONS = [
    "Fever and suspected malaria",
    "Road traffic accident",
    "Complicated childbirth",
    "Acute appendicitis",
    "Severe dehydration",
    "Hypertensive crisis",
    "Post-operative observation",
    "Respiratory distress",
    "Suspected tuberculosis",
    "Diabetic complications",
]

CHIEF_COMPLAINTS = [
    "Fever", "Persistent cough", "Abdominal pain", "Headache", "Joint pain",
    "Shortness of breath", "Fatigue", "Vomiting", "Skin rash", "Chest pain",
]
DIAGNOSES = [
    "Malaria (uncomplicated)", "Upper respiratory infection", "Hypertension",
    "Type 2 diabetes mellitus", "Gastroenteritis", "Anemia", "Typhoid fever",
    "Urinary tract infection", "Osteoarthritis", "Asthma",
]
MEDICATION_CATALOG = [
    ("Artemether-Lumefantrine", "Antimalarial", "tablet"),
    ("Paracetamol", "Analgesic", "tablet"),
    ("Amoxicillin", "Antibiotic", "capsule"),
    ("Oral Rehydration Salts", "Rehydration", "sachet"),
    ("Metformin", "Antidiabetic", "tablet"),
    ("Amlodipine", "Antihypertensive", "tablet"),
    ("Ibuprofen", "Analgesic", "tablet"),
    ("Ceftriaxone", "Antibiotic", "vial"),
    ("Iron-Folic Acid", "Supplement", "tablet"),
    ("Albendazole", "Antiparasitic", "tablet"),
    ("Omeprazole", "Antacid", "capsule"),
    ("Salbutamol Inhaler", "Bronchodilator", "inhaler"),
    ("Insulin (NPH)", "Antidiabetic", "vial"),
    ("Diazepam", "Sedative", "ampoule"),
    ("Oxytocin", "Uterotonic", "ampoule"),
]
LAB_TESTS = [
    "Malaria rapid diagnostic test", "Full blood count", "Blood glucose",
    "Widal test (typhoid)", "Urinalysis", "HIV rapid test", "Hepatitis B surface antigen",
    "Sickle cell screening", "Stool microscopy", "Blood group and crossmatch",
]
SURGICAL_PROCEDURES = [
    "Appendectomy", "Cesarean section", "Hernia repair", "Cataract extraction",
    "Fracture fixation", "Tonsillectomy", "Skin graft", "Laparotomy",
]
INVENTORY_CATALOG = [
    ("Surgical gloves (box)", "Consumables", "box"),
    ("IV cannula 18G", "Consumables", "piece"),
    ("Gauze roll", "Consumables", "roll"),
    ("Syringe 5ml", "Consumables", "piece"),
    ("Suture kit", "Surgical", "kit"),
    ("Blood collection tubes", "Consumables", "box"),
    ("N95 respirator mask", "PPE", "piece"),
    ("Alcohol swabs", "Consumables", "box"),
    ("IV fluid (Ringer's Lactate)", "Fluids", "bag"),
    ("Bandage roll", "Consumables", "roll"),
]
EQUIPMENT_CATALOG = [
    ("Patient monitor", "Monitoring"), ("Infusion pump", "Monitoring"),
    ("Ultrasound scanner", "Imaging"), ("X-ray machine", "Imaging"),
    ("Defibrillator", "Emergency"), ("Anesthesia machine", "Surgical"),
    ("Oxygen concentrator", "Respiratory"), ("Autoclave sterilizer", "Sterilization"),
    ("ECG machine", "Monitoring"), ("Ventilator", "Respiratory"),
]
DISEASE_CONDITIONS = [
    "Malaria", "Cholera", "Measles", "Tuberculosis", "Meningitis",
    "Typhoid fever", "Yellow fever",
]
DOCUMENT_TITLES = [
    ("Infection prevention and control policy", DocumentCategory.POLICY),
    ("Patient consent for surgery", DocumentCategory.CONSENT_FORM),
    ("Monthly morbidity report", DocumentCategory.REPORT),
    ("Discharge summary", DocumentCategory.PATIENT_RECORD),
    ("Laboratory result report", DocumentCategory.LAB_RESULT),
    ("Radiology imaging report", DocumentCategory.IMAGING_REPORT),
    ("Blood transfusion consent form", DocumentCategory.CONSENT_FORM),
    ("Hospital data protection policy", DocumentCategory.POLICY),
]
VENDOR_NAMES = [
    "Sahel MedSupply SARL", "Bamako Pharma Distribution", "West Africa Medical Devices",
    "Mali Hospital Equipment Co.", "Fleuve Niger Logistics",
]


def clear_data(db: Session) -> None:
    for model in (
        AuditLog,
        Document,
        DiseaseCase,
        Invoice,
        Ambulance,
        MaintenanceRequest,
        Equipment,
        PurchaseOrder,
        InventoryItem,
        Surgery,
        ImagingOrder,
        LabOrder,
        Medication,
        EmergencyCase,
        Appointment,
        Encounter,
        Admission,
        Bed,
        Room,
        Patient,
        User,
        Employee,
        Role,
        Permission,
        Department,
    ):
        db.execute(delete(model))
    db.commit()


def seed_permissions(db: Session) -> dict[str, Permission]:
    permissions = {code: Permission(code=code, description=desc) for code, desc in PERMISSION_CATALOG}
    db.add_all(permissions.values())
    db.flush()
    return permissions


def seed_roles(db: Session, permissions: dict[str, Permission]) -> dict[str, Role]:
    roles: dict[str, Role] = {}
    for key, (description, codes) in ROLE_CATALOG.items():
        role = Role(name=key, description=description)
        role.permissions = [permissions[code] for code in codes]
        db.add(role)
        roles[key] = role
    db.flush()
    return roles


def seed_departments(db: Session) -> dict[str, Department]:
    departments = {
        code: Department(name=name, code=code, description=f"{name} department")
        for name, code in DEPARTMENTS
    }
    db.add_all(departments.values())
    db.flush()
    return departments


def seed_rooms_and_beds(
    db: Session, departments: dict[str, Department], available_patients: list[Patient]
) -> None:
    room_type_by_dept = {
        "ICU": RoomType.ICU,
        "SUR": RoomType.OPERATING,
        "INF": RoomType.ISOLATION,
    }
    # Pool of patients eligible to be admitted, one active admission each.
    patient_pool = list(available_patients)
    random.shuffle(patient_pool)

    room_counter = 1
    for dept_code, department in departments.items():
        room_type = room_type_by_dept.get(dept_code, RoomType.GENERAL)
        for _ in range(3):
            room = Room(
                room_number=f"{dept_code}-{room_counter:03d}",
                building="Main Building",
                floor=str(random.randint(1, 4)),
                room_type=room_type,
                department=department,
            )
            db.add(room)
            db.flush()
            bed_count = random.randint(2, 4)
            for bed_index in range(1, bed_count + 1):
                status = random.choices(
                    [BedStatus.AVAILABLE, BedStatus.OCCUPIED, BedStatus.CLEANING, BedStatus.MAINTENANCE],
                    weights=[0.45, 0.4, 0.1, 0.05],
                )[0]
                if status == BedStatus.OCCUPIED and not patient_pool:
                    status = BedStatus.AVAILABLE

                bed = Bed(
                    bed_number=f"{room.room_number}-B{bed_index}",
                    status=status,
                    room=room,
                )
                db.add(bed)

                if status == BedStatus.OCCUPIED:
                    patient = patient_pool.pop()
                    bed.current_patient_id = patient.id
                    db.flush()
                    admitted_at = datetime.now(timezone.utc) - timedelta(
                        hours=random.randint(2, 240)
                    )
                    db.add(
                        Admission(
                            patient_id=patient.id,
                            department_id=department.id,
                            bed_id=bed.id,
                            status=AdmissionStatus.ADMITTED,
                            reason=random.choice(ADMISSION_REASONS),
                            admitted_at=admitted_at,
                        )
                    )
            room_counter += 1
    db.flush()


def seed_staff(
    db: Session, roles: dict[str, Role], departments: dict[str, Department]
) -> dict[str, Employee]:
    dept_cycle = list(departments.values())
    employees: dict[str, Employee] = {}
    for index, (role_key, role) in enumerate(roles.items()):
        first = MALIAN_FIRST_NAMES[index % len(MALIAN_FIRST_NAMES)]
        last = MALIAN_LAST_NAMES[index % len(MALIAN_LAST_NAMES)]
        full_name = f"{first} {last}"
        department = dept_cycle[index % len(dept_cycle)]

        employee = Employee(
            employee_number=f"EMP-{index + 1:04d}",
            full_name=full_name,
            job_title=role.description or role.name,
            department=department,
            phone=f"+223 7{random.randint(0, 9)} {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)}",
            email=f"{role_key.replace('_', '.')}@pointg-hospital.ml",
            hire_date=date.today() - timedelta(days=random.randint(200, 3000)),
        )
        db.add(employee)
        db.flush()
        employees[role_key] = employee

        user = User(
            email=employee.email,
            hashed_password=hash_password(DEMO_PASSWORD),
            full_name=full_name,
            role=role,
            employee=employee,
        )
        db.add(user)
    db.flush()
    return employees


def seed_patients(db: Session, count: int = 200) -> list[Patient]:
    created: list[Patient] = []
    for i in range(count):
        first = random.choice(MALIAN_FIRST_NAMES)
        last = random.choice(MALIAN_LAST_NAMES)
        dob = date.today() - timedelta(days=random.randint(365, 365 * 85))
        patient = Patient(
            patient_number=f"PG-{uuid.uuid4().hex[:8].upper()}",
            first_name=first,
            last_name=last,
            date_of_birth=dob,
            gender=random.choice([Gender.MALE, Gender.FEMALE]),
            phone=f"+223 6{random.randint(0, 9)} {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)}",
            region=random.choice(MALI_REGIONS),
            insurance_category=random.choices(
                [
                    InsuranceCategory.CASH,
                    InsuranceCategory.INSURANCE,
                    InsuranceCategory.GOVERNMENT,
                    InsuranceCategory.CHARITY,
                ],
                weights=[0.5, 0.2, 0.2, 0.1],
            )[0],
        )
        db.add(patient)
        created.append(patient)
        if i % 50 == 0:
            db.flush()
    db.flush()
    return created


def seed_encounters(
    db: Session, patients: list[Patient], employees: dict[str, Employee], departments: dict[str, Department]
) -> None:
    clinicians = [e for k, e in employees.items() if k in ("physician", "nurse", "department_head", "medical_director")]
    dept_list = list(departments.values())
    for _ in range(150):
        patient = random.choice(patients)
        visit_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 180), hours=random.randint(0, 23))
        db.add(
            Encounter(
                patient_id=patient.id,
                clinician_id=random.choice(clinicians).id if clinicians else None,
                department_id=random.choice(dept_list).id,
                encounter_type=random.choice(
                    [EncounterType.OUTPATIENT, EncounterType.INPATIENT, EncounterType.TELEMEDICINE]
                ),
                status=random.choices([EncounterStatus.CLOSED, EncounterStatus.OPEN], weights=[0.85, 0.15])[0],
                visit_at=visit_at,
                chief_complaint=random.choice(CHIEF_COMPLAINTS),
                diagnosis=random.choice(DIAGNOSES),
                temperature_c=round(random.uniform(36.1, 39.5), 1),
                heart_rate=random.randint(58, 118),
                blood_pressure=f"{random.randint(100, 150)}/{random.randint(60, 95)}",
                respiratory_rate=random.randint(14, 24),
                spo2=random.randint(92, 100),
            )
        )
    db.flush()


def seed_appointments(
    db: Session, patients: list[Patient], employees: dict[str, Employee], departments: dict[str, Department]
) -> None:
    providers = [e for k, e in employees.items() if k in ("physician", "department_head", "medical_director")]
    dept_list = list(departments.values())
    now = datetime.now(timezone.utc)
    for _ in range(90):
        patient = random.choice(patients)
        offset_days = random.randint(-30, 21)
        scheduled_at = now + timedelta(days=offset_days, hours=random.randint(8, 17))
        if offset_days < 0:
            status = random.choices(
                [AppointmentStatus.COMPLETED, AppointmentStatus.CANCELLED, AppointmentStatus.NO_SHOW],
                weights=[0.75, 0.15, 0.10],
            )[0]
        else:
            status = AppointmentStatus.SCHEDULED
        db.add(
            Appointment(
                patient_id=patient.id,
                provider_id=random.choice(providers).id if providers else None,
                department_id=random.choice(dept_list).id,
                scheduled_at=scheduled_at,
                duration_minutes=random.choice([15, 30, 45, 60]),
                status=status,
                reason=random.choice(CHIEF_COMPLAINTS),
            )
        )
    db.flush()


def seed_emergency_cases(db: Session, patients: list[Patient], beds: list[Bed]) -> None:
    occupied_or_recent_beds = beds
    for _ in range(25):
        patient = random.choice(patients)
        arrival_at = datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 72))
        status = random.choices(
            [
                EmergencyCaseStatus.WAITING,
                EmergencyCaseStatus.IN_TREATMENT,
                EmergencyCaseStatus.DISCHARGED,
                EmergencyCaseStatus.ADMITTED,
                EmergencyCaseStatus.LEFT_WITHOUT_TREATMENT,
            ],
            weights=[0.15, 0.15, 0.45, 0.15, 0.10],
        )[0]
        db.add(
            EmergencyCase(
                patient_id=patient.id,
                bed_id=random.choice(occupied_or_recent_beds).id
                if status == EmergencyCaseStatus.IN_TREATMENT and occupied_or_recent_beds
                else None,
                triage_level=random.choices([1, 2, 3, 4, 5], weights=[0.05, 0.15, 0.4, 0.3, 0.1])[0],
                chief_complaint=random.choice(CHIEF_COMPLAINTS),
                arrival_at=arrival_at,
                status=status,
            )
        )
    db.flush()


def seed_medications(db: Session) -> None:
    for name, category, unit in MEDICATION_CATALOG:
        stock = random.randint(0, 400)
        reorder = random.randint(30, 100)
        db.add(
            Medication(
                name=name,
                category=category,
                unit=unit,
                stock_quantity=stock,
                reorder_level=reorder,
                unit_cost=round(random.uniform(50, 5000), 2),
                expiry_date=date.today() + timedelta(days=random.randint(30, 720)),
            )
        )
    db.flush()


def seed_lab_orders(db: Session, patients: list[Patient], employees: dict[str, Employee]) -> None:
    orderers = [e for k, e in employees.items() if k in ("physician", "laboratory_technician", "emergency_staff")]
    for _ in range(70):
        patient = random.choice(patients)
        ordered_at = datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 96))
        status = random.choices(
            [LabOrderStatus.ORDERED, LabOrderStatus.IN_PROGRESS, LabOrderStatus.COMPLETED],
            weights=[0.2, 0.15, 0.65],
        )[0]
        completed_at = ordered_at + timedelta(hours=random.randint(1, 12)) if status == LabOrderStatus.COMPLETED else None
        db.add(
            LabOrder(
                patient_id=patient.id,
                ordered_by_id=random.choice(orderers).id if orderers else None,
                test_name=random.choice(LAB_TESTS),
                status=status,
                ordered_at=ordered_at,
                completed_at=completed_at,
                result_value="See report" if status == LabOrderStatus.COMPLETED else None,
                result_flag=random.choices(
                    [LabResultFlag.NORMAL, LabResultFlag.ABNORMAL, LabResultFlag.CRITICAL],
                    weights=[0.7, 0.25, 0.05],
                )[0]
                if status == LabOrderStatus.COMPLETED
                else None,
            )
        )
    db.flush()


def seed_imaging_orders(db: Session, patients: list[Patient], employees: dict[str, Employee]) -> None:
    orderers = [e for k, e in employees.items() if k in ("physician", "radiology_technician", "emergency_staff")]
    body_parts = ["Chest", "Abdomen", "Left leg", "Right arm", "Skull", "Pelvis", "Spine"]
    for _ in range(45):
        patient = random.choice(patients)
        ordered_at = datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 120))
        status = random.choices(
            [ImagingOrderStatus.ORDERED, ImagingOrderStatus.IN_PROGRESS, ImagingOrderStatus.COMPLETED],
            weights=[0.2, 0.15, 0.65],
        )[0]
        completed_at = (
            ordered_at + timedelta(hours=random.randint(1, 24)) if status == ImagingOrderStatus.COMPLETED else None
        )
        db.add(
            ImagingOrder(
                patient_id=patient.id,
                ordered_by_id=random.choice(orderers).id if orderers else None,
                modality=random.choice(
                    [ImagingModality.XRAY, ImagingModality.CT, ImagingModality.MRI, ImagingModality.ULTRASOUND]
                ),
                body_part=random.choice(body_parts),
                status=status,
                ordered_at=ordered_at,
                completed_at=completed_at,
                report_summary="No acute abnormality detected." if status == ImagingOrderStatus.COMPLETED else None,
            )
        )
    db.flush()


def seed_surgeries(db: Session, patients: list[Patient], employees: dict[str, Employee]) -> None:
    surgeons = [e for k, e in employees.items() if k in ("physician", "department_head", "medical_director")]
    now = datetime.now(timezone.utc)
    for _ in range(28):
        patient = random.choice(patients)
        offset_days = random.randint(-30, 14)
        scheduled_at = now + timedelta(days=offset_days, hours=random.randint(7, 16))
        status = (
            random.choices([SurgeryStatus.COMPLETED, SurgeryStatus.CANCELLED], weights=[0.9, 0.1])[0]
            if offset_days < 0
            else random.choices([SurgeryStatus.SCHEDULED, SurgeryStatus.IN_PROGRESS], weights=[0.85, 0.15])[0]
        )
        db.add(
            Surgery(
                patient_id=patient.id,
                surgeon_id=random.choice(surgeons).id if surgeons else None,
                procedure_name=random.choice(SURGICAL_PROCEDURES),
                operating_room=f"OR-{random.randint(1, 4)}",
                scheduled_at=scheduled_at,
                duration_minutes=random.choice([45, 60, 90, 120, 180]),
                status=status,
            )
        )
    db.flush()


def seed_inventory_items(db: Session) -> None:
    for index, (name, category, unit) in enumerate(INVENTORY_CATALOG):
        quantity = random.randint(0, 500)
        reorder = random.randint(20, 100)
        db.add(
            InventoryItem(
                name=name,
                category=category,
                sku=f"INV-{index + 1:04d}",
                quantity_on_hand=quantity,
                reorder_level=reorder,
                unit=unit,
                location=f"Central Store, Shelf {random.randint(1, 20)}",
            )
        )
    db.flush()


def seed_purchase_orders(db: Session) -> None:
    for index in range(18):
        ordered_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 90))
        db.add(
            PurchaseOrder(
                order_number=f"PO-{2026}{index + 1:04d}",
                vendor_name=random.choice(VENDOR_NAMES),
                status=random.choices(
                    [
                        PurchaseOrderStatus.DRAFT,
                        PurchaseOrderStatus.SUBMITTED,
                        PurchaseOrderStatus.APPROVED,
                        PurchaseOrderStatus.RECEIVED,
                        PurchaseOrderStatus.CANCELLED,
                    ],
                    weights=[0.1, 0.2, 0.2, 0.4, 0.1],
                )[0],
                total_amount=round(random.uniform(50_000, 5_000_000), 2),
                ordered_at=ordered_at,
                expected_delivery_at=ordered_at.date() + timedelta(days=random.randint(7, 45)),
            )
        )
    db.flush()


def seed_equipment(db: Session, departments: dict[str, Department]) -> None:
    dept_list = list(departments.values())
    for index, (name, category) in enumerate(EQUIPMENT_CATALOG):
        for unit_index in range(random.randint(1, 3)):
            last_serviced = date.today() - timedelta(days=random.randint(10, 300))
            db.add(
                Equipment(
                    name=name,
                    category=category,
                    serial_number=f"EQ-{index + 1:03d}-{unit_index + 1}",
                    department_id=random.choice(dept_list).id,
                    status=random.choices(
                        [EquipmentStatus.OPERATIONAL, EquipmentStatus.MAINTENANCE, EquipmentStatus.OUT_OF_SERVICE],
                        weights=[0.8, 0.15, 0.05],
                    )[0],
                    last_serviced_at=last_serviced,
                    next_service_due=last_serviced + timedelta(days=180),
                )
            )
    db.flush()


def seed_maintenance_requests(db: Session, departments: dict[str, Department]) -> None:
    issues = [
        "Air conditioning not cooling", "Leaking faucet in ward bathroom", "Flickering corridor lighting",
        "Broken examination table", "Backup generator needs inspection", "Door lock malfunction",
        "Water pressure low in sink", "Ceiling tile water damage",
    ]
    dept_list = list(departments.values())
    for _ in range(16):
        reported_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 45))
        status = random.choices(
            [MaintenanceStatus.OPEN, MaintenanceStatus.IN_PROGRESS, MaintenanceStatus.RESOLVED],
            weights=[0.3, 0.2, 0.5],
        )[0]
        db.add(
            MaintenanceRequest(
                location=f"{random.choice(dept_list).name}, Room {random.randint(100, 499)}",
                department_id=random.choice(dept_list).id,
                issue_description=random.choice(issues),
                priority=random.choice(
                    [MaintenancePriority.LOW, MaintenancePriority.MEDIUM, MaintenancePriority.HIGH, MaintenancePriority.URGENT]
                ),
                status=status,
                reported_at=reported_at,
                resolved_at=reported_at + timedelta(days=random.randint(1, 10))
                if status == MaintenanceStatus.RESOLVED
                else None,
            )
        )
    db.flush()


def seed_ambulances(db: Session, employees: dict[str, Employee]) -> None:
    possible_drivers = list(employees.values())
    locations = ["Hospital garage", "En route to Kati", "En route to Kalaban Coura", "Bamako city center", "Sikasso road checkpoint"]
    for index in range(7):
        status = random.choices(
            [AmbulanceStatus.AVAILABLE, AmbulanceStatus.DISPATCHED, AmbulanceStatus.MAINTENANCE],
            weights=[0.6, 0.3, 0.1],
        )[0]
        db.add(
            Ambulance(
                vehicle_number=f"AMB-{index + 1:02d}",
                status=status,
                current_location=random.choice(locations) if status != AmbulanceStatus.AVAILABLE else "Hospital garage",
                driver_id=random.choice(possible_drivers).id if possible_drivers else None,
                last_dispatch_at=datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 240))
                if status != AmbulanceStatus.AVAILABLE
                else None,
            )
        )
    db.flush()


def seed_invoices(db: Session, patients: list[Patient]) -> None:
    categories = [
        InvoiceCategory.CONSULTATION,
        InvoiceCategory.PROCEDURE,
        InvoiceCategory.PHARMACY,
        InvoiceCategory.LABORATORY,
        InvoiceCategory.RADIOLOGY,
        InvoiceCategory.BED,
    ]
    for index in range(120):
        patient = random.choice(patients)
        issued_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 120))
        due_at = issued_at.date() + timedelta(days=30)
        status = random.choices(
            [InvoiceStatus.PAID, InvoiceStatus.PENDING, InvoiceStatus.OVERDUE, InvoiceStatus.CANCELLED],
            weights=[0.55, 0.2, 0.2, 0.05],
        )[0]
        db.add(
            Invoice(
                patient_id=patient.id,
                invoice_number=f"INV-{2026}{index + 1:05d}",
                category=random.choice(categories),
                amount=round(random.uniform(2_000, 250_000), 2),
                status=status,
                issued_at=issued_at,
                due_at=due_at,
            )
        )
    db.flush()


def seed_disease_cases(db: Session, departments: dict[str, Department], patients: list[Patient]) -> None:
    dept_list = list(departments.values())
    for _ in range(35):
        reported_at = datetime.now(timezone.utc) - timedelta(days=random.randint(0, 90))
        db.add(
            DiseaseCase(
                condition_name=random.choice(DISEASE_CONDITIONS),
                department_id=random.choice(dept_list).id,
                patient_id=random.choice(patients).id,
                reported_at=reported_at,
                status=random.choices(
                    [DiseaseCaseStatus.ACTIVE, DiseaseCaseStatus.RECOVERED, DiseaseCaseStatus.DECEASED],
                    weights=[0.35, 0.6, 0.05],
                )[0],
                severity=random.choices(
                    [DiseaseCaseSeverity.MILD, DiseaseCaseSeverity.MODERATE, DiseaseCaseSeverity.SEVERE],
                    weights=[0.4, 0.45, 0.15],
                )[0],
            )
        )
    db.flush()


def seed_documents(db: Session, patients: list[Patient], employees: dict[str, Employee]) -> None:
    uploaders = list(employees.values())
    for index in range(40):
        title, category = random.choice(DOCUMENT_TITLES)
        db.add(
            Document(
                title=f"{title} #{index + 1}",
                category=category,
                patient_id=random.choice(patients).id
                if category in (DocumentCategory.PATIENT_RECORD, DocumentCategory.LAB_RESULT, DocumentCategory.IMAGING_REPORT, DocumentCategory.CONSENT_FORM)
                else None,
                uploaded_by_id=random.choice(uploaders).id if uploaders else None,
                file_type=random.choice(["pdf", "docx"]),
                uploaded_at=datetime.now(timezone.utc) - timedelta(days=random.randint(0, 200)),
            )
        )
    db.flush()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", help="Delete existing rows before seeding")
    parser.add_argument("--patients", type=int, default=200, help="Number of synthetic patients to create")
    args = parser.parse_args()

    db = SessionLocal()
    try:
        if args.reset:
            print("Clearing existing data...")
            clear_data(db)

        if db.query(User).count() > 0:
            print("Database already seeded. Pass --reset to reseed. Aborting.")
            return

        print("Seeding permissions and roles...")
        permissions = seed_permissions(db)
        roles = seed_roles(db, permissions)

        print("Seeding departments...")
        departments = seed_departments(db)

        print("Seeding staff and login accounts...")
        employees = seed_staff(db, roles, departments)

        print(f"Seeding {args.patients} synthetic patients...")
        patients = seed_patients(db, args.patients)

        print("Seeding rooms, beds, and active admissions...")
        seed_rooms_and_beds(db, departments, patients)
        beds = list(db.query(Bed).all())

        print("Seeding clinical encounters...")
        seed_encounters(db, patients, employees, departments)

        print("Seeding appointments...")
        seed_appointments(db, patients, employees, departments)

        print("Seeding emergency department cases...")
        seed_emergency_cases(db, patients, beds)

        print("Seeding pharmacy medications...")
        seed_medications(db)

        print("Seeding laboratory orders...")
        seed_lab_orders(db, patients, employees)

        print("Seeding radiology orders...")
        seed_imaging_orders(db, patients, employees)

        print("Seeding surgical cases...")
        seed_surgeries(db, patients, employees)

        print("Seeding inventory items...")
        seed_inventory_items(db)

        print("Seeding purchase orders...")
        seed_purchase_orders(db)

        print("Seeding medical equipment...")
        seed_equipment(db, departments)

        print("Seeding facilities maintenance requests...")
        seed_maintenance_requests(db, departments)

        print("Seeding ambulances...")
        seed_ambulances(db, employees)

        print("Seeding invoices...")
        seed_invoices(db, patients)

        print("Seeding public health disease cases...")
        seed_disease_cases(db, departments, patients)

        print("Seeding document library...")
        seed_documents(db, patients, employees)

        db.commit()
        print("Done. Demo login password for all seeded users:", DEMO_PASSWORD)
        print("Login emails follow <role>@pointg-hospital.ml, e.g. system.administrator@pointg-hospital.ml")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
