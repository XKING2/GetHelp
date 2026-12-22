import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db import get_db
from app.main import app
from app.models import Base, Tenant
from app.tenants import validate_tenant_slug


@pytest.mark.parametrize("slug", ["abc", "business-1", "a" * 63])
def test_valid_tenant_slugs_are_accepted(slug: str) -> None:
    assert validate_tenant_slug(slug) == slug


@pytest.mark.parametrize(
    "slug",
    ["", "-business", "business-", "two--parts", "Business", "two_words", "a" * 64,
     "admin", "api", "health", "_next"],
)
def test_invalid_or_reserved_tenant_slugs_are_rejected(slug: str) -> None:
    with pytest.raises(ValueError):
        validate_tenant_slug(slug)


def test_public_tenant_endpoint_returns_only_public_context() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        db.add(Tenant(slug="north-shop", name="North Shop", is_active=True))
        db.commit()

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = TestClient(app).get("/api/public/tenants/north-shop")
        assert response.status_code == 200
        assert response.json() == {"slug": "north-shop", "name": "North Shop"}
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_public_tenant_endpoint_hides_inactive_tenant() -> None:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as db:
        db.add(Tenant(slug="closed-shop", name="Closed Shop", is_active=False))
        db.commit()

    def override_get_db():
        with TestingSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        response = TestClient(app).get("/api/public/tenants/closed-shop")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
