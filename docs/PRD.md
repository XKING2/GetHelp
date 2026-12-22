# GetHelp Product Requirements Document

**Version:** 0.2
**Status:** CEO product decisions D-PRD-001–004 and D-005–014 approved on 2026-12-22; detailed D-009 schedule semantics remain pending.
**Scope:** MVP product behavior. This document is a specification, not authorization to implement or deploy.

## Product summary

GetHelp is a tenant-based service booking product. Each business manages its own users, services, operating hours, availability, bookings, and manually recorded payments. Customers book through the business's slug URL.

## Roles

1. **Superadmin:** platform-level administration, including creating the first and subsequent tenant Admin accounts and manually activating subscriptions (D-013/014 are proposals, pending confirmation).
2. **Admin:** business-tenant administrator; manages tenant users by invitation, services, operating hours, availability, bookings, and manual payment records.
3. **User:** tenant-scoped customer who activates their invited account and requests bookings.

Only these three roles are in MVP. Exact Superadmin operating procedures and proposed D-013/014 require confirmation before implementation.

## Confirmed decisions

- **D-PRD-001:** Admin registers/manages User accounts within their own tenant. Users set their password through a secure invitation/activation flow.
- **D-PRD-002:** A request for an available service/date/time/capacity is confirmed automatically. Availability validation and booking creation must be atomic and server-side to prevent concurrent overbooking.
- **D-PRD-003:** Payments are manual. Admin enters payment information and updates status. No gateway, escrow, or automated processing.
- **D-PRD-004:** Each business has a unique slug URL, e.g. `/business-slug`; slug selects tenant context, reserved system routes are disallowed, and server-side tenant resolution is mandatory.

## Core requirements

- Tenant data and authorization are isolated across every API operation.
- Admin invites Users and manages their membership within the same tenant. Activation tokens must be unguessable, expiring, single-use, and stored safely; exact delivery and expiry policy is open.
- Admin configures business operating hours and service availability. Each service has an estimated duration and configurable booking capacity; default capacity is one per slot.
- A valid available booking request becomes `CONFIRMED` automatically. An unavailable, invalid, or full slot is rejected without a partial booking.
- Booking confirmation is atomic under concurrent requests, with database transaction/constraint protection.
- Admin records and verifies manual payment state: `UNPAID`, `PARTIALLY_PAID`, `PAID`, or `CANCELLED`.
- MVP excludes technician scheduling, workforce allocation, payment gateways, escrow, and automated billing.

## Non-functional requirements

- Enforce tenant scope server-side; never trust a client-supplied tenant ID as authorization.
- Validate slugs against a reserved-route list and normalize consistently.
- Use secure password hashing, activation-token protections, authorization checks, and audit-relevant timestamps.
- Preserve transactional consistency for booking capacity and payment updates.
- Provide useful validation errors without leaking another tenant's data.

## Acceptance summary

The MVP is ready for implementation when the open decisions affecting identity, scheduling, pricing, cancellation, rescheduling, notifications, and subscription behavior are resolved or explicitly accepted as defaults; the API, data, frontend, and QA specifications agree; and cross-tenant access and concurrent booking tests are defined.
