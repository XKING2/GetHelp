# Open Product Decisions

These proposals are **not CEO-approved** and must not silently become implementation requirements. Confirmed decisions D-PRD-001–004 are recorded in `PRD.md`.

| ID | Question | Proposed default (pending confirmation) | Affected areas |
|---|---|---|---|
| D-005 | Login identity? | Email + password; optional phone number | User, auth, activation, API |
| D-006 | Cross-tenant customer identity? | Tenant-scoped customer accounts for MVP | User, data, login, isolation |
| D-007 | Pricing? | Fixed service pricing for initial MVP | Service, booking, payment |
| D-008 | Booking capacity? | One booking per slot by default, configurable by Admin | Availability, booking, database |
| D-009 | Operating hours and blocked dates? | Admin-configured recurring hours and date exceptions; exact timezone, recurrence, slot increments, DST, and edits need definition | Scheduling, availability, tests |
| D-010 | Cancellation policy? | Customer cancellation request; Admin-controlled final cancellation | Booking, capacity, UI, QA |
| D-011 | Rescheduling? | Validate new slot before changing existing booking | Booking transaction, capacity, UI, QA |
| D-012 | Notifications? | In-app notifications initially | UX, API, operations |
| D-013 | Who creates Admin accounts? | Only Superadmin creates the first and later Admin accounts | Role permissions, tenant onboarding |
| D-014 | Subscription activation? | Superadmin manually activates for initial MVP; no automated billing | Tenant lifecycle, Admin access |

## Decision status

- **Confirmed by CEO:** D-PRD-001 User registration; D-PRD-002 automatic atomic booking; D-PRD-003 manual payment; D-PRD-004 slug-based tenant resolution.
- **Open proposals:** D-005 through D-014 above. No proposal is approved by this document.
