# Principal-engineer reference architecture

## Product boundary
One native Android app, with role-aware Warehouse and Rider modes. Kotlin/Jetpack Compose is the mobile runtime. Odoo 20 is the business system of record. The existing PWA remains available as a web reference/workstation, not embedded in the mobile app.

## Logical topology
Android Compose app (Warehouse/Rider, shared design system, ViewModels, repositories, Room cache/outbox, WorkManager, CameraX, location, scanning, notifications)
-> HTTPS authenticated versioned command/query contract
-> Odoo 20 + forwarder_pwa_ops (stock, assignments, risk state, audit, company access, orchestration)
-> Risk Firewall / Address Intelligence (address normalisation, carrier policy, GREEN/AMBER/RED, digital postcode, carrier-safe label lines, recipient verification, outcome learning)
-> provider adapters (carrier, WhatsApp Business, maps/geocoding, push).

## Ownership
- Odoo owns partners, products, stock, pickings, moves, assignments and accepted business transitions.
- Risk service produces assessments; Odoo persists a correlated, auditable decision snapshot.
- Carrier policy is versioned and provider-specific.
- WhatsApp provider owns message transport; Odoo owns workflow correlation and business status.
- Device owns unacknowledged outbox items and captured local evidence only until server acknowledgement.
- Brand config is tenant-scoped, but never substitutes for access control.

## Trust boundaries
1. Android is untrusted; server reauthorises every command.
2. Tenant is derived from authenticated identity and server-side company membership, not a client-supplied company ID.
3. Webhooks validate provider signatures, timestamp/replay window, schema and event idempotency.
4. Risk callbacks correlate to parcel and address version; stale verdicts cannot clear changed addresses.
5. Credentials remain server-side in a secret store.
6. Evidence upload has size/type limits, access checks, retention and malware scanning where appropriate.

## Invariants
- Outgoing dispatch requires a current GREEN decision for the current address snapshot and policy version, or an authorised, reasoned, audited override.
- UNASSESSED, QUEUED, AMBER and RED are not dispatch-clear.
- Address edits invalidate previous clearance.
- Replayed commands are idempotent; transport is at-least-once, not exactly-once.
- Offline capture is provisional until server acknowledgement.
- POD outcomes feed address intelligence; they do not replace pre-dispatch checks.
- Mobile mode is a UX/work assignment, not an authorisation boundary.

## Deployment
Support single-forwarder and multi-forwarder operation. Shared-database tenancy requires company ownership, record rules, attachment/message isolation and job-context enforcement for every custom model. Separate databases may be preferable for stronger isolation. Host routing must use an allowlisted canonical host behind a trusted proxy and fail closed.

## Explicit non-goals
No replacement of Odoo stock as source of truth; no WebView wrapper; no unrestricted model RPC exposed to Android; no client-authoritative risk state; no invented carrier/WhatsApp provider integration.
