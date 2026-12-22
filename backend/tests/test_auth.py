from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password, token_digest
from app.db import get_db
from app.main import app
from app.models import AuthSession, Base, Invitation, Tenant, User


@pytest.fixture
def account_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        tenant_a = Tenant(slug="alpha", name="Alpha", is_active=True)
        tenant_b = Tenant(slug="beta", name="Beta", is_active=True)
        db.add_all([tenant_a, tenant_b])
        db.flush()
        salt, password_hash = hash_password("Admin-Password-123")
        admin = User(
            tenant_id=tenant_a.id,
            email="admin@alpha.example",
            role="ADMIN",
            password_salt=salt,
            password_hash=password_hash,
            is_active=True,
        )
        db.add(admin)
        super_salt, super_hash = hash_password("Superadmin-Password-123")
        superadmin = User(
            tenant_id=None,
            email="root@gethelp.example",
            role="SUPERADMIN",
            password_salt=super_salt,
            password_hash=super_hash,
            is_active=True,
        )
        db.add(superadmin)
        db.flush()
        bearer_token = "test-admin-session-token-value"
        db.add(
            AuthSession(
                user_id=admin.id,
                token_hash=token_digest(bearer_token),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            )
        )
        super_token = "test-superadmin-session-token"
        db.add(
            AuthSession(
                user_id=superadmin.id,
                token_hash=token_digest(super_token),
                expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            )
        )
        db.commit()

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app), bearer_token, super_token, TestingSession
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_invited_user_activates_and_logs_in(account_client) -> None:
    client, admin_token, _, _ = account_client
    response = client.post(
        "/api/tenant/alpha/invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "new.user@alpha.example", "phone": "+620001"},
    )
    assert response.status_code == 200
    invite = response.json()
    assert invite["email"] == "new.user@alpha.example"

    activation = client.post(
        "/api/activation",
        json={
            "tenant_slug": "alpha",
            "token": invite["activation_token"],
            "password": "User-Password-123",
        },
    )
    assert activation.status_code == 200
    assert activation.json() == {"status": "activated"}

    login = client.post(
        "/api/auth/login",
        json={
            "tenant_slug": "alpha",
            "email": "NEW.USER@alpha.example",
            "password": "User-Password-123",
        },
    )
    assert login.status_code == 200
    assert login.json()["token_type"] == "bearer"
    assert "httponly" in login.headers["set-cookie"].lower()
    users = client.get(
        "/api/tenant/alpha/users",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert users.status_code == 200
    assert users.json()[-1]["is_active"] is True
    new_user = next(item for item in users.json() if item["email"] == "new.user@alpha.example")
    deactivate = client.patch(
        f"/api/tenant/alpha/users/{new_user['id']}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"is_active": False},
    )
    assert deactivate.status_code == 200
    protected = client.get("/api/tenant/alpha/users")
    assert protected.status_code == 401

    replay = client.post(
        "/api/activation",
        json={
            "tenant_slug": "alpha",
            "token": invite["activation_token"],
            "password": "Another-Password-123",
        },
    )
    assert replay.status_code == 400


def test_admin_cannot_invite_into_another_tenant(account_client) -> None:
    client, admin_token, _, _ = account_client
    response = client.post(
        "/api/tenant/beta/invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "user@beta.example"},
    )
    assert response.status_code == 403


def test_invitation_token_is_tenant_bound(account_client) -> None:
    client, admin_token, _, _ = account_client
    invite = client.post(
        "/api/tenant/alpha/invitations",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"email": "user@alpha.example"},
    ).json()
    response = client.post(
        "/api/activation",
        json={
            "tenant_slug": "beta",
            "token": invite["activation_token"],
            "password": "User-Password-123",
        },
    )
    assert response.status_code == 400


def test_superadmin_creates_tenant_and_admin_invitation(account_client) -> None:
    client, _, super_token, _ = account_client
    headers = {"Authorization": f"Bearer {super_token}"}
    created = client.post(
        "/api/admin/tenants", headers=headers, json={"slug": "gamma", "name": "Gamma"}
    )
    assert created.status_code == 200
    invite = client.post(
        "/api/admin/invitations",
        headers=headers,
        json={"tenant_slug": "gamma", "email": "admin@gamma.example"},
    )
    assert invite.status_code == 200
    activation = client.post(
        "/api/activation",
        json={
            "tenant_slug": "gamma",
            "token": invite.json()["activation_token"],
            "password": "Admin-Password-123",
        },
    )
    assert activation.status_code == 200
    login = client.post(
        "/api/auth/login",
        json={
            "tenant_slug": "gamma",
            "email": "admin@gamma.example",
            "password": "Admin-Password-123",
        },
    )
    assert login.status_code == 200


def test_superadmin_can_login_without_tenant_slug(account_client) -> None:
    client, _, _, _ = account_client
    assert client.get("/api/auth/me").status_code == 401
    login = client.post(
        "/api/auth/login",
        json={"email": "root@gethelp.example", "password": "Superadmin-Password-123"},
    )
    assert login.status_code == 200
    assert "httponly" in login.headers["set-cookie"].lower()
    identity = client.get("/api/auth/me")
    assert identity.status_code == 200
    assert identity.json() == {"email": "root@gethelp.example", "role": "SUPERADMIN", "tenant_slug": None}


def test_login_session_cookie_can_be_revoked(account_client) -> None:
    client, _, _, _ = account_client
    login = client.post(
        "/api/auth/login",
        json={
            "tenant_slug": "alpha",
            "email": "admin@alpha.example",
            "password": "Admin-Password-123",
        },
    )
    assert login.status_code == 200
    assert "httponly" in login.headers["set-cookie"].lower()
    logout = client.post("/api/auth/logout")
    assert logout.status_code == 200
    users = client.get("/api/tenant/alpha/users")
    assert users.status_code == 401
