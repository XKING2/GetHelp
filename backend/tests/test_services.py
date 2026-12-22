from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password, token_digest
from app.db import get_db
from app.main import app
from app.models import AuthSession, Base, Service, Tenant, User
from datetime import datetime, timedelta, timezone


def test_tenant_service_catalog_and_admin_access() -> None:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        alpha = Tenant(slug="alpha", name="Alpha", is_active=True)
        beta = Tenant(slug="beta", name="Beta", is_active=True)
        db.add_all([alpha, beta])
        db.flush()
        salt, digest = hash_password("Admin-Password-123")
        admin = User(tenant_id=alpha.id, email="admin@alpha.example", role="ADMIN", password_salt=salt, password_hash=digest, is_active=True)
        db.add(admin)
        db.flush()
        token = "alpha-admin-session"
        db.add(AuthSession(user_id=admin.id, token_hash=token_digest(token), expires_at=datetime.now(timezone.utc) + timedelta(hours=1)))
        beta_service = Service(tenant_id=beta.id, name="Beta service", estimated_duration_minutes=30, price=Decimal("12.50"), currency="USD", is_active=True)
        db.add(beta_service)
        db.commit()
        beta_service_id = beta_service.id

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    try:
        headers = {"Authorization": f"Bearer {token}"}
        created = client.post(
            "/api/tenant/alpha/services",
            headers=headers,
            json={"name": "Consultation", "description": "Initial service", "estimated_duration_minutes": 45, "price": "25.00", "currency": "usd"},
        )
        assert created.status_code == 200
        service = created.json()
        assert service["currency"] == "USD"
        assert service["price"] == "25.00"

        public_alpha = client.get("/api/public/tenants/alpha/services")
        assert [row["name"] for row in public_alpha.json()] == ["Consultation"]
        public_beta = client.get("/api/public/tenants/beta/services")
        assert [row["name"] for row in public_beta.json()] == ["Beta service"]

        deactivate = client.put(
            f"/api/tenant/alpha/services/{service['id']}",
            headers=headers,
            json={**service, "is_active": False},
        )
        assert deactivate.status_code == 200
        assert client.get("/api/public/tenants/alpha/services").json() == []

        wrong_tenant = client.put(
            f"/api/tenant/alpha/services/{beta_service_id}",
            headers=headers,
            json={"name": "Changed", "estimated_duration_minutes": 30, "price": "1.00", "currency": "USD"},
        )
        assert wrong_tenant.status_code == 404
        beta_private_list = client.get("/api/tenant/beta/services", headers=headers)
        assert beta_private_list.status_code == 403

        invalid = client.post(
            "/api/tenant/alpha/services",
            headers=headers,
            json={"name": "Bad duration", "estimated_duration_minutes": 0, "price": "-1", "currency": "USD"},
        )
        assert invalid.status_code == 422
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
