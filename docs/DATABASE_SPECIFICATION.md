# Database Specification

This is a logical specification. Tenant, User, Invitation and AuthSession entities plus their initial additive migration are implemented; other entities and constraints are planned work.

## Entities

- **Tenant:** id, unique normalized slug, name, status, timestamps.
- **User:** id, tenant_id, email, optional phone, scrypt password salt/hash, role (`SUPERADMIN`, `ADMIN`, `USER`), active state. Tenant-scoped identities are approved by D-006.
- **Invitation:** id, tenant_id, user_id, SHA-256 token hash, expiry, used_at. Never store raw activation token.
- **AuthSession:** id, user_id, opaque token hash, expiry, revoked_at. Raw tokens are delivered only in an HttpOnly cookie and are not stored in the database.
- **Service:** implemented id, tenant_id, name, description, estimated_duration_minutes, fixed price, currency code, active state. Currency is entered explicitly per service because no default currency was approved.
- **OperatingHours / BlockedDate / Availability:** tenant-scoped schedule configuration and capacity; precise recurrence/slot model awaits D-009.
- **Booking:** id, tenant_id, user_id, service_id, start/end, status, timestamps. Store enough immutable booking snapshot data if later service edits must not rewrite history; confirm exact fields.
- **PaymentRecord:** id, tenant_id, booking_id, amount, currency, status (`UNPAID`, `PARTIALLY_PAID`, `PAID`, `CANCELLED`), reference/notes, recorded_by, timestamps. No gateway token fields.
- **Subscription:** tenant_id, status and manual activation metadata if D-014 is approved.

## Integrity and isolation

- Unique constraint on normalized tenant slug; reject reserved slugs at validation and enforce uniqueness in the database.
- Tenant-scoped foreign keys/queries must prevent cross-tenant relationships. Consider composite tenant/resource keys or equivalent service-layer safeguards.
- Booking capacity must be protected in a transaction using an appropriate row lock or atomic capacity counter plus constraints. Concurrent tests must prove capacity is never exceeded.
- Persist booking and payment actor/timestamps for auditability.
- Index tenant_id on every tenant-owned table and relevant lookup fields.
- Activation token stored as a hash, single use, expiring, and tenant-bound.
- Session tokens are stored as hashes, expire after 12 hours, and are revoked on logout or when an Admin deactivates the User.
- Define deletion/retention policy before implementation; avoid cascading deletion of financial or booking history without an approved policy.

## Pending data decisions

Currency and monetary precision, installment representation, customer identity uniqueness, schedule recurrence/timezone/DST, booking state transitions, retention, and audit-event depth require confirmation.
