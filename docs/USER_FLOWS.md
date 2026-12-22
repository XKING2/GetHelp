# User Flows

## User invitation and activation

1. Admin, authenticated in tenant A, enters a User's invitation details.
2. Server verifies Admin permission and tenant A; creates a pending invitation with a secure, expiring, single-use activation token.
3. User receives the invitation using the delivery channel selected after D-005 confirmation.
4. User opens the activation link, sets their own password, and submits.
5. Server validates token, tenant binding, expiry and unused state atomically; activates the account and invalidates the token.

## Superadmin tenant and Admin onboarding

1. Superadmin signs in at `/superadmin/login`; the API verifies the session role before showing the console.
2. Superadmin creates a tenant using a validated unique slug and business name.
3. Superadmin invites the first tenant Admin by email and optional phone.
4. The Admin activation link is copied and delivered through an approved secure channel; it is single-use and expires after 24 hours.
5. The Admin sets their own password through `/activate` and then signs in at the tenant's slug URL.

## Automatic booking

1. User opens `/{tenant-slug}`. Server resolves and validates the tenant from the slug.
2. User selects an active service, date and offered time; the UI displays availability based on server data.
3. User submits a booking request.
4. Server re-resolves tenant, validates user membership, service, operating hours, duration, blocked dates and capacity, then reserves capacity and creates `CONFIRMED` booking in one transaction.
5. If no capacity remains or the slot is invalid, server rejects the request and creates no booking. UI refreshes availability.

## Manual payment recording

1. Admin opens a booking in their tenant.
2. Admin records amount/reference/date and sets `UNPAID`, `PARTIALLY_PAID`, `PAID`, or `CANCELLED` after manual verification.
3. Server validates tenant/booking association and allowed state/value rules, persists an audit timestamp and actor, and returns the updated record.
4. No gateway call or automated charge occurs.

## Admin scheduling setup

Admin configures operating hours and blocked dates, creates services with estimated duration, and configures availability/capacity. Detailed recurrence, timezone, slot generation and edit-impact rules remain open under D-009.
