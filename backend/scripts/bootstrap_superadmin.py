"""Create the first platform Superadmin through interactive terminal prompts."""

from getpass import getpass

from sqlalchemy import select

from app.auth import hash_password, normalize_email
from app.db import SessionLocal
from app.models import User


def main() -> None:
    email = normalize_email(input("Superadmin email: "))
    password = getpass("Password (12+ characters): ")
    if len(password) < 12:
        raise SystemExit("Password must be at least 12 characters")
    confirm = getpass("Confirm password: ")
    if password != confirm:
        raise SystemExit("Passwords do not match")

    with SessionLocal() as db:
        existing = db.scalar(
            select(User).where(User.tenant_id.is_(None), User.role == "SUPERADMIN")
        )
        if existing is not None:
            raise SystemExit("A Superadmin already exists; bootstrap refused")
        salt, password_hash = hash_password(password)
        db.add(
            User(
                tenant_id=None,
                email=email,
                role="SUPERADMIN",
                password_salt=salt,
                password_hash=password_hash,
                is_active=True,
            )
        )
        db.commit()
    print("Superadmin created.")


if __name__ == "__main__":
    main()
