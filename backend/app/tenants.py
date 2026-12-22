"""Tenant slug validation and public lookup helpers."""

import re

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Tenant

SLUG_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
RESERVED_SLUGS = frozenset(
    {
        "admin",
        "api",
        "activate",
        "auth",
        "assets",
        "docs",
        "health",
        "login",
        "logout",
        "openapi.json",
        "register",
        "redoc",
        "robots.txt",
        "sitemap.xml",
        "signup",
        "static",
        "_next",
    }
)


def validate_tenant_slug(slug: str) -> str:
    """Return a canonical lowercase slug or raise ValueError."""
    canonical = slug.lower()
    if canonical != slug or not SLUG_PATTERN.fullmatch(canonical) or "--" in canonical:
        raise ValueError("slug must be lowercase alphanumeric words separated by hyphens")
    if canonical in RESERVED_SLUGS:
        raise ValueError("slug is reserved")
    return canonical


def get_public_tenant(db: Session, slug: str) -> Tenant:
    try:
        canonical = validate_tenant_slug(slug)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Business not found") from exc

    tenant = db.scalar(
        select(Tenant).where(Tenant.slug == canonical, Tenant.is_active.is_(True))
    )
    if tenant is None:
        raise HTTPException(status_code=404, detail="Business not found")
    return tenant
