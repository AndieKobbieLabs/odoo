# Architecture decision records

## ADR-001 Native Android
Use Kotlin + Jetpack Compose, not WebView/TWA. Device capabilities and durable offline work require native integration. Translate design and workflow intent; do not embed the DOM.

## ADR-002 One app, two modes
One installable app with Warehouse and Rider experiences. Share identity, API, design system, sync and release lifecycle. Server permissions remain role/assignment scoped.

## ADR-003 Keep Odoo core clean
Implement in forwarder_pwa_ops. Do not patch web, stock, mail or auth core except a separately reviewed upstream fix.

## ADR-004 PWA as reference
Preserve existing PWA source/assets. Extract routes, screenshots, state transitions and interaction patterns into parity specs. Mobile runtime has no PWA dependency.

## ADR-005 Server-authoritative risk
Server enforces current GREEN clearance or explicit manager override with reason and audit at dispatch. Client state is display/UX only.

## ADR-006 Offline transactional outbox
Room stores bounded operational read model and durable commands. WorkManager drains when possible. Every command has UUID idempotency key, entity version, actor/device, schema version and status. Delivery is at-least-once; server deduplicates.

## ADR-007 Tenant isolation
Company scoping applies to every custom record, access rule, query, attachment, webhook and scheduled job. Tenant resolution uses trusted host configuration plus authenticated membership.

## ADR-008 Provider adapters
Risk, carrier, WhatsApp, maps and push are adapters with explicit contracts, timeout/retry policy, observability and contract tests.

## ADR-009 Visual parity, native semantics
Preserve Odoo hierarchy, color, typography, density and interaction intent; use native touch feedback, accessibility and navigation.

## ADR-010 Evidence lifecycle
Evidence capture, upload and delivery outcome are separate states. Keep local evidence until durable acknowledgement; retries reuse evidence IDs.
