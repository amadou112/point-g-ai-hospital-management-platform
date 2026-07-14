from collections.abc import Generator
from datetime import date

import psycopg
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings
from app.db.base import Base
from app.main import app
from app.api.deps import get_current_user
from app.db.session import get_db
from app.core.security import hash_password
from app.models.bed import Bed, BedStatus
from app.models.department import Department
from app.models.employee import Employee
from app.models.patient import Gender, Patient
from app.models.rbac import Permission, Role
from app.models.room import Room
from app.models.user import User

TEST_DB_NAME = "pghmp_test"


@pytest.fixture(autouse=True)
def _force_auth_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    # Tests must behave the same regardless of the developer's local
    # DISABLE_AUTH setting in backend/.env.
    monkeypatch.setattr(settings, "disable_auth", False)


def _admin_database_url() -> str:
    # Swap the target database in DATABASE_URL for the default "postgres" maintenance db.
    base_url = settings.database_url.rsplit("/", 1)[0]
    return f"{base_url}/postgres"


def _test_database_url() -> str:
    base_url = settings.database_url.rsplit("/", 1)[0]
    return f"{base_url}/{TEST_DB_NAME}"


@pytest.fixture(scope="session", autouse=True)
def _create_test_database() -> Generator[None, None, None]:
    admin_conn = psycopg.connect(_admin_database_url().replace("+psycopg", ""), autocommit=True)
    try:
        exists = admin_conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (TEST_DB_NAME,)
        ).fetchone()
        if not exists:
            admin_conn.execute(f'CREATE DATABASE "{TEST_DB_NAME}"')
    finally:
        admin_conn.close()

    engine = create_engine(_test_database_url())
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture(scope="session")
def engine():
    return create_engine(_test_database_url())


@pytest.fixture
def db_session(engine) -> Generator[Session, None, None]:
    connection = engine.connect()
    transaction = connection.begin()
    session_factory = sessionmaker(bind=connection, autoflush=False, autocommit=False)
    session = session_factory()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def _get_db_override() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _get_db_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.pop(get_db, None)
    app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def department(db_session: Session) -> Department:
    dept = Department(name="Emergency Department", code="EMG", description="Test department")
    db_session.add(dept)
    db_session.flush()
    return dept


@pytest.fixture
def physician_role(db_session: Session) -> Role:
    permissions = [
        Permission(code="dashboard:view", description="View dashboard"),
        Permission(code="patients:view", description="View patients"),
        Permission(code="patients:manage", description="Manage patients"),
    ]
    db_session.add_all(permissions)
    db_session.flush()

    role = Role(name="physician", description="Physician")
    role.permissions = permissions
    db_session.add(role)
    db_session.flush()
    return role


@pytest.fixture
def test_user(db_session: Session, physician_role: Role, department: Department) -> User:
    employee = Employee(
        employee_number="EMP-0001",
        full_name="Test Physician",
        job_title="Physician",
        department=department,
    )
    db_session.add(employee)
    db_session.flush()

    user = User(
        email="physician@pointg-hospital.ml",
        hashed_password=hash_password("Demo1234!"),
        full_name="Test Physician",
        role=physician_role,
        employee=employee,
    )
    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def authenticated_client(client: TestClient, test_user: User) -> TestClient:
    client.app.dependency_overrides[get_current_user] = lambda: test_user
    return client


@pytest.fixture
def view_only_user(db_session: Session, department: Department) -> User:
    permission = Permission(code="patients:view", description="View patients")
    db_session.add(permission)
    db_session.flush()

    role = Role(name="lab_technician", description="Laboratory Technician")
    role.permissions = [permission]
    db_session.add(role)
    db_session.flush()

    employee = Employee(
        employee_number="EMP-0002",
        full_name="Test Lab Tech",
        job_title="Laboratory Technician",
        department=department,
    )
    db_session.add(employee)
    db_session.flush()

    user = User(
        email="labtech@pointg-hospital.ml",
        hashed_password=hash_password("Demo1234!"),
        full_name="Test Lab Tech",
        role=role,
        employee=employee,
    )
    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def view_only_client(client: TestClient, view_only_user: User) -> TestClient:
    client.app.dependency_overrides[get_current_user] = lambda: view_only_user
    return client


@pytest.fixture
def nurse_role(db_session: Session) -> Role:
    permissions = [
        Permission(code="dashboard:view", description="View dashboard"),
        Permission(code="patients:view", description="View patients"),
        Permission(code="beds:manage", description="Manage bed and room assignments"),
    ]
    db_session.add_all(permissions)
    db_session.flush()

    role = Role(name="nurse", description="Nurse")
    role.permissions = permissions
    db_session.add(role)
    db_session.flush()
    return role


@pytest.fixture
def nurse_user(db_session: Session, nurse_role: Role, department: Department) -> User:
    employee = Employee(
        employee_number="EMP-0003",
        full_name="Test Nurse",
        job_title="Nurse",
        department=department,
    )
    db_session.add(employee)
    db_session.flush()

    user = User(
        email="nurse@pointg-hospital.ml",
        hashed_password=hash_password("Demo1234!"),
        full_name="Test Nurse",
        role=nurse_role,
        employee=employee,
    )
    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def nurse_client(client: TestClient, nurse_user: User) -> TestClient:
    client.app.dependency_overrides[get_current_user] = lambda: nurse_user
    return client


@pytest.fixture
def room(db_session: Session, department: Department) -> Room:
    room_ = Room(room_number="EMG-101", building="Main", floor="1", department=department)
    db_session.add(room_)
    db_session.flush()
    return room_


@pytest.fixture
def available_bed(db_session: Session, room: Room) -> Bed:
    bed_ = Bed(bed_number="EMG-101-B1", status=BedStatus.AVAILABLE, room=room)
    db_session.add(bed_)
    db_session.flush()
    return bed_


@pytest.fixture
def another_available_bed(db_session: Session, room: Room) -> Bed:
    bed_ = Bed(bed_number="EMG-101-B2", status=BedStatus.AVAILABLE, room=room)
    db_session.add(bed_)
    db_session.flush()
    return bed_


@pytest.fixture
def patient(db_session: Session) -> Patient:
    patient_ = Patient(
        patient_number="PG-TESTADM1",
        first_name="Aissata",
        last_name="Traore",
        date_of_birth=date(1990, 1, 1),
        gender=Gender.FEMALE,
    )
    db_session.add(patient_)
    db_session.flush()
    return patient_
