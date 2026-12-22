# API Specification

Endpoint names below are resource shapes, not frozen versioned contracts. Every route must enforce authentication where required, resolve tenant context server-side, and apply tenant membership checks. Tenant and account onboarding routes listed as implemented are part of the current feature branch.

| Area | Proposed operation | Rule |
|---|---|---|
| Tenant | `GET /api/public/tenants/{slug}` | Implemented: validate lowercase slug/reserved routes; return active tenant slug and name only |
| Tenant | `POST /api/admin/tenants` | Implemented: Superadmin creates tenant with validated unique slug |
| Admin onboarding | `POST /api/admin/invitations` | Implemented: Superadmin invites an Admin into an existing tenant |
| User onboarding | `POST /api/tenant/{slug}/invitations` | Implemented: tenant Admin invites a User within own tenant |
| Activation | `POST /api/activation` | Implemented: validate tenant-bound single-use token; user sets password |
| Auth | `POST /api/auth/login` | Implemented: email/password; tenant slug for tenant users, omitted for Superadmin; sets an HttpOnly cookie |
| Auth | `GET /api/auth/me` | Implemented: returns current email, role, and tenant slug only |
| Auth | `POST /api/auth/logout` | Implemented: revoke current session and clear cookie |
| Services | `GET /api/public/tenants/{slug}/services` | Implemented: active services and fixed price only |
| Services | `GET/POST /api/tenant/{slug}/services` | Implemented: tenant Admin lists/creates services |
| Services | `PUT /api/tenant/{slug}/services/{id}` | Implemented: tenant Admin updates service fields or availability state |
| Availability | `GET /api/tenant/{slug}/availability` | Server-computed availability from schedule and capacity |
| Booking | `POST /api/tenant/{slug}/bookings` | Atomic validation and reservation; `CONFIRMED` only when available |
| Booking | `GET /api/tenant/{slug}/bookings` | User sees own; Admin sees tenant bookings |
| Accounts | `GET /api/tenant/{slug}/users` | Implemented: same-tenant Admin only |
| Accounts | `PATCH /api/tenant/{slug}/users/{id}` | Implemented: Admin activates/deactivates same-tenant User; deactivation revokes sessions |
| Payment | `POST/PATCH /api/tenant/{slug}/bookings/{id}/payment` | Admin-only manual record/status; no gateway integration |

## Booking API behavior

Request includes service, requested start time and required booking details; it must not choose trusted tenant_id or confirmation status. Server returns confirmed booking on success. Full/invalid slot returns a stable conflict/validation response and no partial booking. Concurrent requests are serialized or conditionally committed against capacity.

## Security requirements

- Derive effective tenant from validated slug plus authenticated membership; verify resource tenant on every operation.
- Prevent IDOR (accessing another tenant's record by changing an ID), mass assignment of role/status/tenant, and slug-based authorization bypass.
- Use generic errors for unauthorized cross-tenant resource lookups; do not expose existence or details.
- Define CSRF/session/token strategy, rate limits, password reset and audit requirements before contract freeze.
- Admin invitation currently returns a one-time activation token only in the authenticated Admin response; no email provider is configured or called. Deliver the resulting link through an approved secure channel for local testing. Production onboarding must not launch until a trusted delivery channel and rate limiting are in place.
- Tenant users authenticate with a 12-hour HttpOnly, SameSite=Lax cookie; it is Secure on HTTPS. `FRONTEND_ORIGINS` must list exact trusted frontend origins. Default values are local development origins only.
