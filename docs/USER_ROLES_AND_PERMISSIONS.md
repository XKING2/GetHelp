# User Roles and Permissions

Roles are exactly **Superadmin**, **Admin**, and **User**. Every tenant-scoped operation must resolve the tenant server-side and authorize the actor against that tenant. A slug or tenant ID in a request is context, never proof of permission.

| Capability | Superadmin | Admin | User |
|---|---|---|---|
| Create/manage business tenant | Platform-level; exact scope pending confirmation | — | — |
| Create first/subsequent Admin | Proposed D-013: yes | — | — |
| Manage tenant Users by secure invitation | Platform support details pending | Own tenant only | — |
| Set own password via activation | — | — | Yes |
| Manage services, hours, availability, capacity | — | Own tenant only | — |
| Request and view own bookings | — | Manage tenant bookings | Own tenant only |
| Automatically confirm eligible booking | System behavior | System behavior | System behavior |
| Enter/update manual payment records | Platform support details pending | Own tenant only | No payment processing; view own status (details pending) |
| Activate subscription manually | Proposed D-014: yes | — | — |

## Authorization rules

- Tenant Admin may only invite, view, update, or deactivate Users belonging to their tenant.
- Users may access only their own profile and bookings within the resolved tenant.
- Tenant Admin may manage bookings and payment records only in their tenant.
- Superadmin cross-tenant powers are limited to explicit platform functions; access to customer/payment details needs a defined policy before implementation.
- Apply authorization to every read, write, export, and nested resource lookup; return non-enumerating errors where practical.
- Account activation must bind the invitation to its intended tenant and user, and must not grant access merely from knowing a slug.

## Open policy details

Authentication identity is proposed as email/password with optional phone (D-005). User visibility of payment details, Admin deactivation effects, Superadmin support access, and role audit requirements need confirmation.
