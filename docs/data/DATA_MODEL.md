# Proposed data model

This is a design model. Final models and fields must be reconciled with the actual Odoo 20 source and addon implementation before migrations are written.

## Existing Odoo records to integrate

- `res.company` / company membership for tenant or operating entity context.
- `res.users` and groups for identity and permissions.
- `res.partner` for customers, recipients and contact information.
- `stock.picking` for shipment/transfer operational records where the business process maps to Odoo stock.
- `stock.move` and `stock.move.line` for product movement and parcel contents where appropriate.
- `ir.attachment` for evidence files, with strict access control.
- `mail.message` and activities for communications/audit context where suitable.

Do not overload stock picking with every detail of a parcel network. Introduce separate models when lifecycle, cardinality or access semantics differ.

## Proposed Forwarder domain models

| Model concept | Purpose |
|---|---|
| Forwarder workspace/profile | Tenant-specific operational and branding configuration |
| Carrier profile | Carrier/service constraints and credentials reference |
| Carrier rule version | Immutable version of field/format requirements |
| Risk assessment | Decision, reason codes, policy version and evaluated address version |
| Recovery session | WhatsApp recovery state linked to shipment/recipient |
| Delivery point | Door-level location and instructions with provenance |
| Delivery point revision | Immutable change history or equivalent audit trail |
| POD submission | Evidence metadata and verification lifecycle |
| Integration event | Durable inbound/outbound event record |
| Sync command receipt | Idempotency and command outcome record |
| Operational override | Actor, reason, scope, approval and expiry |

## Suggested shipment fields

The original brief references concepts such as risk state, digital postcode, carrier-safe lines, GPS latitude/longitude and risk reasons. Treat these as candidate fields, not confirmed schema. Prefer relational records for multiple assessments, multiple address versions, evidence and history rather than storing complex arrays in a single selection/text field.

## Data invariants

- Preserve raw submitted address.
- Carrier-safe output is derived and versioned.
- A risk decision references the exact address version evaluated.
- A delivery point records provenance and verification state.
- Tenant scope is enforced on all related records.
- Evidence metadata and file access are separately authorised.
- State transitions are validated server-side.
- Overrides are attributable and auditable.
- Deletion/retention rules cover backups, logs, attachments and integration payloads.

## Migration approach

1. Inspect actual Odoo stock/partner models and installed modules.
2. Define addon models and access groups.
3. Add constraints and indexes for tenant, shipment, status and idempotency.
4. Add migration tests and sample data.
5. Backfill only from trustworthy existing values; do not infer verified door data from raw addresses.
