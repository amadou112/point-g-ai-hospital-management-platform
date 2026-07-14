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
from app.models.audit_log import AuditLog  # noqa: E402
from app.models.bed import Bed, BedStatus  # noqa: E402
from app.models.department import Department  # noqa: E402
from app.models.employee import Employee  # noqa: E402
from app.models.patient import Gender, InsuranceCategory, Patient  # noqa: E402
from app.models.rbac import Permission, Role  # noqa: E402
from app.models.room import Room, RoomType  # noqa: E402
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


def clear_data(db: Session) -> None:
    for model in (AuditLog, Admission, Bed, Room, Patient, User, Employee, Role, Permission, Department):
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


def seed_staff(db: Session, roles: dict[str, Role], departments: dict[str, Department]) -> None:
    dept_cycle = list(departments.values())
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

        user = User(
            email=employee.email,
            hashed_password=hash_password(DEMO_PASSWORD),
            full_name=full_name,
            role=role,
            employee=employee,
        )
        db.add(user)
    db.flush()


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
        seed_staff(db, roles, departments)

        print(f"Seeding {args.patients} synthetic patients...")
        patients = seed_patients(db, args.patients)

        print("Seeding rooms, beds, and active admissions...")
        seed_rooms_and_beds(db, departments, patients)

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
