# System architecture

## Overview

The system has three primary layers and external actors:

1. **Native Operations App** — one Android application with Warehouse and Rider modes.
2. **Odoo 20 + `forwarder_pwa_ops`** — identity, tenancy, operational records, workflow orchestration, integration endpoints and audit history.
3. **Risk Firewall + Address Intelligence** — address assessment, carrier policy, recipient recovery, door intelligence and asynchronous outcome verification.

Recipients interact through WhatsApp. Carriers receive validated shipment data through approved carrier integrations or controlled export/label mechanisms.

```mermaid
flowchart TB
  subgraph Users
    W[Warehouse clerk]
    D[Dispatcher / operations]
    R[Rider / driver]
    C[Recipient]
  end
  subgraph Native["Native Android Operations App"]
    Shell[Role-aware app shell]
    WM[Warehouse mode]
    RM[Rider mode]
    Local[Room local store and outbox]
    Device[Camera / scanner / GPS / notifications]
    Shell --> WM
    Shell --> RM
    WM --> Local
    RM --> Local
    Device --> WM
    Device --> RM
  end
  subgraph Odoo["Odoo 20 Community"]
    Addon[forwarder_pwa_ops]
    Stock[stock.picking / stock.move.line]
    Partner[res.partner and delivery points]
    Auth[Users, groups and record rules]
    Audit[Mail / activities / audit events]
    Addon --> Stock
    Addon --> Partner
    Addon --> Auth
    Addon --> Audit
  end
  subgraph Intelligence["Forwarder intelligence"]
    Risk[Risk Firewall]
    Carrier[Carrier rules and label formatter]
    Recovery[WhatsApp recovery orchestration]
    Door[Door intelligence]
    Verify[Async POD / risk verification]
  end
  W --> Shell
  D --> Shell
  R --> Shell
  Shell <-->|HTTPS API / authenticated RPC| Addon
  Addon <--> Risk
  Risk --> Carrier
  Risk --> Recovery
  Recovery <--> C
  Recovery --> Door
  Door --> Carrier
  Local <-->|idempotent sync| Addon
  Addon --> Verify
  Verify --> Audit
```

## Responsibility boundaries

### Native Android client

Owns presentation and device interaction: navigation, screen state, local cache, local outbox, scanning, camera capture, signature input, location capture, notifications and user-visible sync status. It does not own authoritative risk decisions, carrier policy, tenant membership or final stock state.

### Odoo and addon

Owns durable business records and authorisation. The addon should expose narrow commands and queries rather than allowing the mobile client to write arbitrary models/fields. Server methods validate permissions, tenant scope, state transitions and business invariants.

### Intelligence services

Own specialised decisions and integrations. A Risk Firewall decision must be explainable and versioned. Carrier adapters must be selected by configured carrier profile. WhatsApp webhooks must be authenticated and idempotent. External services must not be allowed to mutate Odoo records without validated service identity and tenant context.

## Trust boundaries

- Android device ↔ Odoo API: TLS, user authentication, scoped authorisation, rate limits.
- Odoo ↔ intelligence service: service authentication, signed requests, replay protection and narrow payloads.
- WhatsApp provider ↔ webhook: provider signature verification, timestamp/replay checks and idempotent message handling.
- Odoo ↔ carrier: per-tenant credentials, adapter isolation and request/response audit.
- Tenant ↔ tenant: strict company/tenant filtering and attachment access controls.

## Deployment topology

A practical initial topology is one Odoo deployment with PostgreSQL and a separately deployable worker/service boundary for long-running external work. Multi-tenant operation may be implemented as multiple companies/databases depending on the isolation requirement. Do not assume Odoo multi-company automatically satisfies every forwarder data-isolation requirement; validate the chosen model.

## Availability and failure behaviour

- Mobile app remains usable for explicitly supported cached/offline tasks.
- Unsent commands remain in a durable local outbox.
- External provider outages do not erase the original request or silently approve a risk.
- A pending risk check remains pending and is visible.
- Dispatch gates are enforced server-side, not only by hiding a button in the app.
- Reconciliation tools expose stuck jobs, repeated failures and manual-review cases.
