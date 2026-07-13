import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.audit_log import AuditLog
from app.models.rbac import Role
from app.models.user import User


def test_login_success_sets_cookies_and_returns_user(client: TestClient, test_user: User) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "Demo1234!"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == test_user.email
    assert body["role"] == "physician"
    assert "patients:view" in body["permissions"]
    assert settings.session_cookie_name in response.cookies
    assert settings.refresh_cookie_name in response.cookies


def test_login_wrong_password_returns_401(client: TestClient, test_user: User) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "wrong-password"},
    )

    assert response.status_code == 401


def test_login_unknown_email_returns_401(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@pointg-hospital.ml", "password": "whatever"},
    )

    assert response.status_code == 401


def test_me_without_session_returns_401(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_login_then_me_round_trip(client: TestClient, test_user: User) -> None:
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "Demo1234!"},
    )
    assert login_response.status_code == 200

    me_response = client.get("/api/v1/auth/me")
    assert me_response.status_code == 200
    assert me_response.json()["email"] == test_user.email


def test_login_records_audit_event(client: TestClient, test_user: User, db_session: Session) -> None:
    client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "Demo1234!"},
    )

    entry = db_session.scalars(
        select(AuditLog).where(AuditLog.action == "login", AuditLog.user_id == test_user.id)
    ).one_or_none()

    assert entry is not None
    assert entry.entity_type == "user"


def test_logout_clears_cookies(client: TestClient, test_user: User) -> None:
    client.post(
        "/api/v1/auth/login",
        json={"email": test_user.email, "password": "Demo1234!"},
    )

    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 204

    me_response = client.get("/api/v1/auth/me")
    assert me_response.status_code == 401


def test_disable_auth_bypasses_login_with_system_administrator(
    client: TestClient,
    db_session: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    admin_role = Role(name="system_administrator", description="System Administrator")
    db_session.add(admin_role)
    db_session.flush()
    admin_user = User(
        email="system.administrator@pointg-hospital.ml",
        hashed_password=hash_password("Demo1234!"),
        full_name="Test Admin",
        role=admin_role,
    )
    db_session.add(admin_user)
    db_session.flush()

    monkeypatch.setattr(settings, "disable_auth", True)

    response = client.get("/api/v1/auth/me")
    assert response.status_code == 200
    assert response.json()["email"] == "system.administrator@pointg-hospital.ml"


def test_disable_auth_without_seeded_admin_returns_401(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "disable_auth", True)

    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401
