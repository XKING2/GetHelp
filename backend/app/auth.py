"""Password and opaque bearer-session helpers."""

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Cookie, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db
from .models import AuthSession, User

bearer = HTTPBearer(auto_error=False)
SESSION_LIFETIME = timedelta(hours=12)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return base64.urlsafe_b64encode(salt).decode(), base64.urlsafe_b64encode(digest).decode()


def verify_password(password: str, salt_text: str | None, expected_text: str | None) -> bool:
    if not salt_text or not expected_text:
        return False
    try:
        salt = base64.urlsafe_b64decode(salt_text.encode())
        _, actual_text = hash_password(password, salt)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual_text, expected_text)


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    session_cookie: str | None = Cookie(default=None, alias="gethelp_session"),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials if credentials is not None and credentials.scheme.lower() == "bearer" else session_cookie
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    session = db.scalar(
        select(AuthSession).where(AuthSession.token_hash == token_digest(token))
    )
    now = datetime.now(timezone.utc)
    if session is None or session.revoked_at is not None:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    expiry = session.expires_at
    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    if expiry <= now:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return user
