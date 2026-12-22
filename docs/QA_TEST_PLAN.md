# QA Test Plan

Tests cover frontend flow, API authorization, database integrity and negative/concurrent cases. These are planned acceptance scenarios; no application coding or tests are included in this documentation change.

## Registration and roles

- Admin in tenant A invites a User; user sets password via valid activation and can authenticate.
- Expired, reused, malformed, or tenant-mismatched activation is rejected; raw token is never returned by normal APIs or stored in plaintext.
- Tenant A Admin cannot invite/manage tenant B users. User cannot access another user's profile/bookings. Superadmin boundaries match the confirmed policy.
- Attempts to mass-assign tenant, role, or account status are rejected.

## Tenant routing and isolation

- Valid unique slug resolves correct business context; reserved, malformed, unknown, inactive, and case/normalization variants follow one documented rule.
- Every tenant API rejects cross-tenant resource IDs and does not leak records through list, detail, update, or error responses.
- Frontend links and navigation preserve the current slug and do not route tenant pages into reserved system paths.

## Automatic booking and scheduling

- Available service/time within operating hours and capacity produces `CONFIRMED` automatically.
- Public tenant pages expose active service details and fixed price; tenant Admin can create and update services within their tenant only.
- Invalid service duration or negative price is rejected; inactive services are omitted from the public catalogue.
- Outside-hours, blocked-date, inactive service, invalid duration, and full capacity requests are rejected with no booking record.
- Parallel requests at capacity one produce exactly one confirmed booking; at capacity N they never produce more than N.
- Failed transaction leaves no partial reservation; retry after conflict refreshes availability.
- UI shows server-derived availability and handles conflict by refreshing, not claiming success.

## Manual payment

- Admin records each supported status and sees persisted result.
- User/other tenant cannot update payment. Invalid status and cross-tenant booking association are rejected.
- Verify no payment gateway dependency, outbound charge, escrow, or automated payment processing exists.

## Open-decision coverage

Before acceptance, add tests for final identity, schedule recurrence/timezone, cancellation/rescheduling, notification and subscription policies once CEO decisions are made.
