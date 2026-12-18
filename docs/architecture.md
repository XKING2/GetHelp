# Architecture Baseline

## Planned components

| Component | Location | Local address | Entry command (after setup) |
| --- | --- | --- | --- |
| Frontend | frontend/ | http://127.0.0.1:3000 | npm run dev |
| Backend API | backend/ | http://127.0.0.1:8000 | .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000 |
| PostgreSQL | native Windows service | 127.0.0.1:5432 | Windows service |
| Backend tests | backend/tests/ | n/a | backend\.venv\Scripts\python.exe -m pytest -q |
| Browser E2E | tests/e2e/ | http://127.0.0.1:3000 | npm run test:e2e |

## Dependency rules

- Install Node packages only inside the relevant project folder; never use global npm installs.
- Install Python backend packages only inside backend\.venv.
- Pin versions in requirements files and lockfiles. Commit lockfiles.
- Use loopback addresses for local development and tests.
- Never commit secrets; backend/.env stays ignored and local only.
