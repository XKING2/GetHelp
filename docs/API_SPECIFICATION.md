# API Specification

Endpoint names below are resource shapes, not frozen versioned contracts. Every route must enforce authentication where required, resolve tenant context server-side, and apply tenant membership checks. The public tenant lookup is implemented in the current foundation slice; account/auth endpoints remain upcoming work.

| Area | Proposed operation | Rule |
|---|---|---|
| Tenant | `GET /api/public/tenants/{slug}` | Implemented: validate lowercase slug/reserved routes; return active tenant slug and name only |
| Activation | `POST /api/tenant/{slug}/invitations` | Admin only, own tenant; issue secure invitation |
| Activation | `POST /api/activation/complete` | Validate single-use token; user establishes password |
| Auth | `POST /api/auth/login` | Identity choice pending D-005; tenant context required for tenant users |
| Services | `GET/POST /api/tenant/{slug}/services` | Public-safe active listing; Admin-only mutations |
| Availability | `GET /api/tenant/{slug}/availability` | Server-computed availability from schedule and capacity |
| Booking | `POST /api/tenant/{slug}/bookings` | Atomic validation and reservation; `CONFIRMED` only when available |
| Booking | `GET /api/tenant/{slug}/bookings` | User sees own; Admin sees tenant bookings |
| Payment | `POST/PATCH /api/tenant/{slug}/bookings/{id}/payment` | Admin-only manual record/status; no gateway integration |

## Booking API behavior

Request includes service, requested start time and required booking details; it must not choose trusted tenant_id or confirmation status. Server returns confirmed booking on success. Full/invalid slot returns a stable conflict/validation response and no partial booking. Concurrent requests are serialized or conditionally committed against capacity.

## Security requirements

- Derive effective tenant from validated slug plus authenticated membership; verify resource tenant on every operation.
- Prevent IDOR (accessing another tenant's record by changing an ID), mass assignment of role/status/tenant, and slug-based authorization bypass.
- Use generic errors for unauthorized cross-tenant resource lookups; do not expose existence or details.
- Define CSRF/session/token strategy, rate limits, password reset and audit requirements before contract freeze.
