# GetHelp

Private engineering repository for GetHelp.

## Planned stack

- Frontend: Next.js (TypeScript, App Router) in frontend/
- Backend: FastAPI (Python) in backend/
- Database: local PostgreSQL
- QA: pytest and Playwright with project-local checks

Setup is applied in separately approved stages.

## Layout

- frontend/ - Next.js application
- backend/ - FastAPI service and backend tests
- tests/e2e/ - Playwright browser and API checks
- docs/ - architecture and working agreements
- scripts/ - local helper scripts

Never commit .env files, passwords, tokens, private keys, or database dumps. Local services bind to loopback unless the CEO approves otherwise.
