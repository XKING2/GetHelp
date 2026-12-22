from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from .db import check_database, get_db
from .tenants import get_public_tenant

app = FastAPI(title="GetHelp API", version="0.1.0")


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
