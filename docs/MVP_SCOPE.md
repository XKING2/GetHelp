# MVP Scope

## Included

- Three roles: Superadmin, Admin and User.
- Tenant Admin-managed User invitations with secure user-set-password activation.
- Unique slug tenant entry and server-side tenant identification/isolation.
- Admin-managed services, estimated duration, operating hours, availability and configurable capacity (default one per slot).
- Automatically confirmed bookings when valid capacity exists, with transactional protection against concurrent double booking.
- Admin-managed manual payment records with `UNPAID`, `PARTIALLY_PAID`, `PAID`, `CANCELLED` states.
- Frontend and backend behavior, QA coverage, and clear authorization/error handling.

## Excluded

- Technician scheduling, workforce allocation, and advanced dispatch.
- Payment gateway, escrow, automated payment capture or billing.
- Automated subscription billing.
- Any capability not stated here or in the confirmed requirements until scoped and approved.

## Decisions still needed

See [OPEN_DECISIONS.md](OPEN_DECISIONS.md). Proposed defaults are not approved requirements. In particular, identity, customer tenant scope, pricing, schedule rules, cancellation, rescheduling, notifications, Admin creation, and subscription operations must be resolved before affected implementation.
