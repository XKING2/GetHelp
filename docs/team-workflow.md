# Team Workflow - Planned Operating Boundaries

Chief of Staff and Head of Project Management is the single coordinator and reporting owner.

## Planned delivery roles (not created until a separately approved stage)

| Role | Path ownership | Core responsibility |
| --- | --- | --- |
| Frontend Developer | frontend/** | Next.js UI, client-side integration, frontend checks |
| Backend Developer | backend/app/**, backend/alembic/**, backend/requirements*.txt, backend/alembic.ini | FastAPI API, persistence, migrations, backend unit tests under backend/tests/** |
| QA Engineer | tests/**, backend/tests/** | Functional, regression and browser E2E tests; evidence-based defect reports; does not edit application code |

Root files, docs, shared configuration and cross-path changes require Project Manager assignment.

## Git and review rules

- Branch from main for each assigned task; never push directly to main or force-push.
- Use a feature branch and pull request for every change, even though GitHub cannot enforce this on the current plan. No agent may push directly to main or force-push.
- Every change must reference a documented task or issue, have its full diff inspected, and include applicable test/verification evidence and review before integration.
- CEO approval is required for each specific merge into main, after the CEO reviews the actual PR and evidence. Stage approval does not approve a later merge.
- Never print, copy, commit or expose credentials, tokens or .env contents.
- No global installs, external messages, spending, deployments, repo creation, system changes, or agent changes without explicit CEO approval.
