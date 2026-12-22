# Feature Specifications

## Accounts and authentication

Admin-managed tenant Users enter through invitation/activation and choose their own password. Activation must be single-use, expiring, tenant-bound, and protected against token disclosure/replay. Login identity, phone use, delivery channel, expiry duration, reset flow, and lockout policy are open (D-005).

## Tenant resolution

Public business pages use `/{slug}`. A central reserved-route list prevents collisions with system paths such as `login`, `admin`, `api`, and `health`. Server validates syntax, canonical form, existence, and tenant status on every request; all tenant APIs derive scope from authenticated membership and validated context.

## Services and availability

Admin manages the tenant's service catalogue with a unique service name per tenant, optional description, fixed non-negative price, explicit three-letter currency code, estimated duration (1–1440 minutes), and active state. Public pages show active services only. Admin can deactivate/reactivate services; cross-tenant reads and writes are denied. Admin also manages business operating hours, blocked dates, and capacity. Capacity defaults to one per slot and is configurable (approved D-008). Rules for recurring schedules, timezone, slot increments, DST, exceptions and changes after bookings remain unresolved (D-009).

## Booking

Eligible requests automatically receive `CONFIRMED`. Slot eligibility is checked on the server immediately before reservation. Reservation and booking write happen in a single database transaction; a capacity constraint/locking strategy must ensure concurrent submissions cannot exceed capacity. Reject invalid/full slots with no booking side effect. No technician assignment or advanced workforce planning.

## Payments

MVP payment entry is manual by Admin. States: `UNPAID`, `PARTIALLY_PAID`, `PAID`, `CANCELLED`. No payment gateway, escrow, billing automation, or automatic status changes. Amount/currency, multiple installments, refunds, and whether `CANCELLED` means booking or payment cancellation need confirmation.

## Cancellation and rescheduling

Proposed D-010: customer may request cancellation; Admin makes final cancellation decision. Proposed D-011: validate a new slot before modifying an existing booking. Both await CEO confirmation. Do not release capacity or alter a confirmed booking until explicit policy is defined.

## Notifications and subscriptions

Proposed D-012: in-app notifications initially. Proposed D-014: Superadmin manually activates subscriptions; no automated billing. Both await confirmation.
