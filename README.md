# GetHelp

Private engineering repository for GetHelp.

## Planned stack

- Frontend: Next.js (TypeScript, App Router) in frontend/
- Backend: FastAPI (Python) in backend/
- Database: local PostgreSQL
- QA: pytest and Playwright with project-local checks

Setup is applied in separately approved stages.

## Account onboarding foundation

The backend includes tenant creation, Admin and User invitations, user-set-password activation, email/password login, and Admin User management. The first Superadmin is created through the interactive command below after configuring `backend/.env` and applying the reviewed migration:

```powershell
cd backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe scripts\bootstrap_superadmin.py
```

The bootstrap prompts for the email and password without placing the password in command history. Invitation links are returned to the authenticated inviter for manual secure delivery because no email provider is configured. This local onboarding flow is not ready for public production until an approved delivery provider, rate limits, and recovery flows are in place.

## Layout

- frontend/ - Next.js application
- backend/ - FastAPI service and backend tests
- tests/e2e/ - Playwright browser and API checks
- docs/ - architecture and working agreements
- scripts/ - local helper scripts

Never commit .env files, passwords, tokens, private keys, or database dumps. Local services bind to loopback unless the CEO approves otherwise.
