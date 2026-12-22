import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Cookie, Depends, FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .auth import current_user, hash_password, normalize_email, token_digest, verify_password
from .config import settings
from .db import check_database, get_db
from .models import AuthSession, Invitation, Service, Tenant, User
from .schemas import (
    ActivationRequest,
    CreateTenantRequest,
    InviteAdminRequest,
    InviteResponse,
    InviteUserRequest,
    LoginRequest,
    LoginResponse,
    UserStatusUpdate,
)
from .service_schemas import ServiceInput
from .tenants import get_public_tenant, validate_tenant_slug

app = FastAPI(title="GetHelp API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.frontend_origins.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db", tags=["health"])
def health_db() -> dict[str, str]:
    check_database()
    return {"status": "ok", "database": "ok"}


@app.get("/api/public/tenants/{slug}", tags=["tenants"])
def public_tenant(slug: str, db: Session = Depends(get_db)) -> dict[str, str]:
    tenant = get_public_tenant(db, slug)
    return {"slug": tenant.slug, "name": tenant.name}


def _service_json(service: Service) -> dict[str, object]:
    return {
        "id": service.id,
        "name": service.name,
        "description": service.description,
        "estimated_duration_minutes": service.estimated_duration_minutes,
        "price": service.price,
        "currency": service.currency,
        "is_active": service.is_active,
    }


@app.get("/api/public/tenants/{slug}/services", tags=["services"])
def public_services(slug: str, db: Session = Depends(get_db)) -> list[dict[str, object]]:
    tenant = get_public_tenant(db, slug)
    services = db.scalars(
        select(Service).where(Service.tenant_id == tenant.id, Service.is_active.is_(True)).order_by(Service.name)
    ).all()
    return [_service_json(service) for service in services]


@app.get("/api/tenant/{slug}/services", tags=["services"])
def list_services(
    slug: str,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")
    services = db.scalars(select(Service).where(Service.tenant_id == tenant.id).order_by(Service.name)).all()
    return [_service_json(service) for service in services]


@app.post("/api/tenant/{slug}/services", tags=["services"])
def create_service(
    slug: str,
    request: ServiceInput,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")
    service = Service(tenant_id=tenant.id, **request.model_dump())
    db.add(service)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not create service; name may already exist")
    db.refresh(service)
    return _service_json(service)


@app.put("/api/tenant/{slug}/services/{service_id}", tags=["services"])
def update_service(
    slug: str,
    service_id: int,
    request: ServiceInput,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")
    service = db.scalar(select(Service).where(Service.id == service_id, Service.tenant_id == tenant.id))
    if service is None:
        raise HTTPException(status_code=404, detail="Service not found")
    for key, value in request.model_dump().items():
        setattr(service, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Could not update service; name may already exist")
    db.refresh(service)
    return _service_json(service)


def _create_invitation(
    db: Session,
    tenant: Tenant,
    email: str,
    phone: str | None,
    role: str,
) -> InviteResponse:
    email = normalize_email(email)
    existing = db.scalar(select(User).where(User.tenant_id == tenant.id, User.email == email))
    if existing is not None:
        raise HTTPException(status_code=409, detail="User already exists in this business")
    user = User(tenant_id=tenant.id, email=email, phone=phone, role=role, is_active=False)
    db.add(user)
    db.flush()
    token = secrets.token_urlsafe(32)
    expiry = datetime.now(timezone.utc) + timedelta(hours=24)
    db.add(
        Invitation(
            tenant_id=tenant.id,
            user_id=user.id,
            token_hash=token_digest(token),
            expires_at=expiry,
        )
    )
    db.commit()
    return InviteResponse(email=email, activation_token=token, expires_at=expiry.isoformat())


@app.post("/api/admin/tenants", tags=["tenants"])
def create_tenant(
    request: CreateTenantRequest,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    if actor.role != "SUPERADMIN":
        raise HTTPException(status_code=403, detail="Superadmin access required")
    try:
        slug = validate_tenant_slug(request.slug)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if db.scalar(select(Tenant).where(Tenant.slug == slug)) is not None:
        raise HTTPException(status_code=409, detail="Business slug is already in use")
    tenant = Tenant(slug=slug, name=request.name.strip(), is_active=True)
    db.add(tenant)
    db.commit()
    return {"slug": tenant.slug, "name": tenant.name}


@app.post("/api/admin/invitations", response_model=InviteResponse, tags=["accounts"])
def invite_admin(
    request: InviteAdminRequest,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> InviteResponse:
    if actor.role != "SUPERADMIN":
        raise HTTPException(status_code=403, detail="Superadmin access required")
    tenant = get_public_tenant(db, request.tenant_slug)
    return _create_invitation(db, tenant, request.email, request.phone, "ADMIN")


@app.post("/api/tenant/{slug}/invitations", response_model=InviteResponse, tags=["accounts"])
def invite_user(
    slug: str,
    request: InviteUserRequest,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> InviteResponse:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")

    return _create_invitation(db, tenant, request.email, request.phone, "USER")


@app.post("/api/activation", tags=["accounts"])
def activate_account(request: ActivationRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    tenant = get_public_tenant(db, request.tenant_slug)
    invitation = db.scalar(
        select(Invitation).where(
            Invitation.tenant_id == tenant.id,
            Invitation.token_hash == token_digest(request.token),
        )
    )
    now = datetime.now(timezone.utc)
    if invitation is None or invitation.used_at is not None:
        raise HTTPException(status_code=400, detail="Activation link is invalid or expired")
    expiry = invitation.expires_at
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    if expiry <= now:
        raise HTTPException(status_code=400, detail="Activation link is invalid or expired")

    claimed = db.execute(
        update(Invitation)
        .where(Invitation.id == invitation.id, Invitation.used_at.is_(None))
        .values(used_at=now)
    )
    if claimed.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=400, detail="Activation link is invalid or expired")
    user = db.get(User, invitation.user_id)
    if user is None or user.is_active:
        db.rollback()
        raise HTTPException(status_code=400, detail="Activation link is invalid or expired")
    user.password_salt, user.password_hash = hash_password(request.password)
    user.is_active = True
    db.commit()
    return {"status": "activated"}


@app.post("/api/auth/login", response_model=LoginResponse, tags=["accounts"])
def login(payload: LoginRequest, response: Response, request: Request, db: Session = Depends(get_db)) -> LoginResponse:
    tenant_id = None
    if payload.tenant_slug is not None:
        tenant_id = get_public_tenant(db, payload.tenant_slug).id
    user = db.scalar(select(User).where(User.tenant_id == tenant_id, User.email == normalize_email(payload.email), User.is_active.is_(True)))
    if user is None or not verify_password(payload.password, user.password_salt, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = secrets.token_urlsafe(32)
    expiry = datetime.now(timezone.utc) + timedelta(hours=12)
    db.add(AuthSession(user_id=user.id, token_hash=token_digest(token), expires_at=expiry))
    db.commit()
    response.set_cookie(
        key="gethelp_session",
        value=token,
        httponly=True,
        secure=(
            request.url.scheme == "https"
            or request.url.hostname not in {"localhost", "127.0.0.1", "testserver"}
        ),
        samesite="lax",
        max_age=12 * 60 * 60,
        path="/api",
    )
    return LoginResponse(expires_at=expiry.isoformat())


@app.get("/api/auth/me", tags=["accounts"])
def who_am_i(actor: User = Depends(current_user), db: Session = Depends(get_db)) -> dict[str, object]:
    tenant = db.get(Tenant, actor.tenant_id) if actor.tenant_id is not None else None
    return {
        "email": actor.email,
        "role": actor.role,
        "tenant_slug": tenant.slug if tenant is not None else None,
    }


@app.post("/api/auth/logout", tags=["accounts"])
def logout(
    response: Response,
    session_cookie: str | None = Cookie(default=None, alias="gethelp_session"),
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    if session_cookie:
        session = db.scalar(
            select(AuthSession).where(AuthSession.token_hash == token_digest(session_cookie))
        )
        if session is not None:
            session.revoked_at = datetime.now(timezone.utc)
            db.commit()
    response.delete_cookie("gethelp_session", path="/api", httponly=True, samesite="lax")
    return {"status": "logged_out"}


@app.get("/api/tenant/{slug}/users", tags=["accounts"])
def list_tenant_users(
    slug: str,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")
    users = db.scalars(select(User).where(User.tenant_id == tenant.id).order_by(User.id)).all()
    return [
        {"id": user.id, "email": user.email, "phone": user.phone, "role": user.role, "is_active": user.is_active}
        for user in users
    ]


@app.patch("/api/tenant/{slug}/users/{user_id}", tags=["accounts"])
def update_tenant_user(
    slug: str,
    user_id: int,
    request: UserStatusUpdate,
    actor: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    tenant = get_public_tenant(db, slug)
    if actor.role != "ADMIN" or actor.tenant_id != tenant.id:
        raise HTTPException(status_code=403, detail="Tenant administrator access required")
    user = db.scalar(select(User).where(User.id == user_id, User.tenant_id == tenant.id))
    if user is None or user.role != "USER":
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = request.is_active
    if not request.is_active:
        sessions = db.scalars(select(AuthSession).where(AuthSession.user_id == user.id, AuthSession.revoked_at.is_(None))).all()
        now = datetime.now(timezone.utc)
        for auth_session in sessions:
            auth_session.revoked_at = now
    db.commit()
    return {"id": user.id, "email": user.email, "is_active": user.is_active}
