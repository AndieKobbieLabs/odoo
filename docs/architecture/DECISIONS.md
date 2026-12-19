# Architecture decisions

These decisions are the current target direction. Revisit them through documented changes rather than informal drift.

## ADR-001 — Native-first operational client

**Status:** Accepted target.

Warehouse clerks and riders use one native Android application with role-aware Warehouse and Rider modes. The app is not a TWA, WebView wrapper or PWA runtime. Native UI is implemented in Kotlin/Jetpack Compose.

**Reason:** full control over camera, scanning, location, background work, push, local persistence and the operational experience.

**Consequence:** native screens and workflows must be implemented and tested. The Odoo web UI is not automatically the native UI.

## ADR-002 — Preserve the PWA as source/reference, not runtime dependency

**Status:** Accepted target.

Keep upstream Odoo PWA/web source and any custom web implementation in the repository. Extract UI tokens, screen structure, routes, interaction semantics, state transitions, validation rules and workflow behaviour to guide the native port. Warehouse/Rider operations must not depend on opening the PWA.

**Reason:** preserve useful existing work and avoid losing proven Odoo interaction patterns while still delivering native UX.

**Consequence:** maintain parity specifications and tests. Do not promise automatic code-level parity between Owl and Compose.

## ADR-003 — Odoo remains the system of record

**Status:** Accepted target.

Odoo owns users, tenant/company context, partners, pickings, move lines, operational state, attachments and audit history. Native local storage is a cache and durable command outbox, not a competing master database.

## ADR-004 — Keep Forwarder domain logic out of generic UI foundation

**Status:** Accepted target.

Reusable mobile primitives (theme tokens, shell, navigation, offline infrastructure, device adapters, common status/exception components) belong in a shared UI/mobile foundation. Forwarder-specific risk scoring, carrier constraints, address recovery and door intelligence belong in the Forwarder domain addon/services.

**Reason:** avoid coupling unrelated Odoo applications to logistics policy.

## ADR-005 — Asynchronous verification after POD capture

**Status:** Accepted target.

The rider can submit POD evidence without waiting for an external fraud/risk service. Odoo records evidence and enqueues verification. The verification result updates the shipment/evidence state later.

**Consequence:** represent pending, cleared, flagged and failed/retry states; do not treat pending as cleared.

## ADR-006 — Server-side dispatch enforcement

**Status:** Accepted target.

Carrier label creation and dispatch transitions must enforce required Risk Firewall and carrier-validation conditions server-side. Client-side buttons are usability controls only.

## ADR-007 — Tenant isolation is independent of branding

**Status:** Accepted target.

White-label theme, app name and logo do not provide security. Tenant/company scope must be validated for every query, mutation, file, webhook and background job.

## ADR-008 — Google AI Studio is a development workbench

**Status:** Accepted target.

Google AI Studio may assist code generation and iteration using curated source/context files. It is not the authoritative repository, build pipeline, runtime backend or substitute for Gradle/Android SDK validation. Generated code must be reviewed, tested and committed through normal version control.

## ADR-009 — Contract-first integration

**Status:** Proposed.

Document API payloads, event schemas, error semantics, idempotency and versioning before implementing native and server clients independently. Prefer narrow domain commands to arbitrary ORM access.
