from fastapi import FastAPI

from .db import check_database

app = FastAPI(title="GetHelp API", version="0.1.0")


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/db", tags=["health"])
def health_db() -> dict[str, str]:
    check_database()
    return {"status": "ok", "database": "ok"}
