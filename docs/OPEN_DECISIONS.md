# Open Product Decisions

On 2026-12-22 the CEO approved the proposed defaults D-005–D-014 in chat. These are now product decisions for MVP, subject to the detailed limits noted in D-009. Confirmed decisions D-PRD-001–004 are recorded in `PRD.md`.

| ID | Question | Proposed default (pending confirmation) | Affected areas |
|---|---|---|---|
| D-005 | Login identity | **Approved:** Email + password; optional phone number | User, auth, activation, API |
| D-006 | Cross-tenant customer identity | **Approved:** Tenant-scoped customer accounts for MVP | User, data, login, isolation |
| D-007 | Pricing | **Approved:** Fixed service pricing for initial MVP | Service, booking, payment |
| D-008 | Booking capacity | **Approved:** One booking per slot by default, configurable by Admin | Availability, booking, database |
| D-009 | Operating hours and blocked dates | **Approved:** Admin-configured recurring hours and date exceptions. Exact timezone, recurrence behavior, slot increments, DST, and effects of schedule edits remain unspecified and must be resolved before implementation of those details. | Scheduling, availability, tests |
| D-010 | Cancellation policy | **Approved:** Customer cancellation request; Admin-controlled final cancellation | Booking, capacity, UI, QA |
| D-011 | Rescheduling | **Approved:** Validate new slot before changing existing booking | Booking transaction, capacity, UI, QA |
| D-012 | Notifications | **Approved:** In-app notifications initially | UX, API, operations |
| D-013 | Who creates Admin accounts | **Approved:** Only Superadmin creates the first and later Admin accounts | Role permissions, tenant onboarding |
| D-014 | Subscription activation | **Approved:** Superadmin manually activates for initial MVP; no automated billing | Tenant lifecycle, Admin access |

## Decision status

- **Confirmed by CEO:** D-PRD-001 User registration; D-PRD-002 automatic atomic booking; D-PRD-003 manual payment; D-PRD-004 slug-based tenant resolution.
- **CEO-approved 2026-12-22:** D-005 through D-014 as marked above.
