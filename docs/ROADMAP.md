# Implementation roadmap

This roadmap sequences work by dependency. It is not a statement that these features are already implemented.

## Phase 0 — repository and source inventory

- Confirm Odoo 20 branch/revision and licensing notices.
- Inventory installed addons and relevant web/PWA source.
- Confirm actual custom addon directory and current code status.
- Produce route, model, field, asset and dependency inventory.
- Agree tenant isolation model and target Android minimum SDK.

**Exit:** verified source inventory and approved architecture.

## Phase 1 — domain contracts and Odoo foundation

- Create `forwarder_pwa_ops` addon scaffold.
- Define tenant/workspace configuration and groups.
- Define shipment risk, carrier profile, recovery, delivery point and POD records.
- Implement server-side dispatch gate and audit events.
- Define versioned API schemas and idempotency.
- Add Python tests for access and invariants.

**Exit:** testable Odoo domain/API with synthetic shipments; no native UI dependency.

## Phase 2 — native app shell and authentication

- Create Kotlin/Compose project.
- Implement workspace resolution, login and secure token handling.
- Build shared design tokens, app shell and role-aware navigation.
- Connect to staging API and show server-derived capabilities.

**Exit:** authenticated user sees only permitted Warehouse/Rider mode and data.

## Phase 3 — Warehouse workflows

- Inbound queue, scan, shipment detail and exception triage.
- Risk explanation and address recovery status.
- Carrier validation and dispatch readiness.
- Offline queue for approved actions.

**Exit:** end-to-end warehouse workflow passes API, UI and offline tests.

## Phase 4 — Rider workflows

- Assignment/stop list, parcel verification and delivery detail.
- Navigation hand-off, attempt outcomes, CameraX POD and signature.
- Offline evidence storage/upload.
- Async verification status and exception handling.

**Exit:** rider can execute and evidence a delivery without synchronous risk-service dependency.

## Phase 5 — intelligence integrations

- Carrier adapters and rule versioning.
- WhatsApp Business provider integration and webhook hardening.
- Door intelligence reuse and correction history.
- Risk policy tuning from anonymised, consented operational outcomes.

**Exit:** provider sandbox tests and measurable end-to-end recovery outcomes.

## Phase 6 — production hardening

- Tenant isolation/security testing.
- Load, offline, process-death and device compatibility tests.
- Monitoring, runbooks, backup/restore and incident response.
- Controlled pilot with a small number of forwarders and explicit success metrics.

**Exit:** release criteria approved; no unresolved critical security or workflow defects.
