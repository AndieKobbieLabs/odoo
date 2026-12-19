# Documentation

This documentation defines the target architecture for the AndieKobbieLabs Odoo 20 distribution and its native Forwarder Operations product.

## Read in this order

1. [Product brief](product/PRODUCT_BRIEF.md) — the customer problem and product boundaries.
2. [System architecture](architecture/SYSTEM_ARCHITECTURE.md) — how the mobile client, Odoo and intelligence services fit together.
3. [Architecture decisions](architecture/DECISIONS.md) — the constraints that prevent architectural drift.
4. [Native Android app](native/ANDROID_APP.md) — the single app and its Warehouse/Rider modes.
5. [PWA port guide](native/PWA_PORT_GUIDE.md) — use the existing Odoo PWA as source/reference, not runtime UI.
6. [Workflows](workflows/WORKFLOWS.md) — operational journeys and state transitions.
7. Domain and integration specifications — Risk Firewall, address intelligence, carrier rules and WhatsApp.
8. Cross-cutting specifications — API, data, security, offline, quality and deployment.
9. [Roadmap](ROADMAP.md) — delivery sequence and exit criteria.

## Document status

All documents in this folder are design specifications unless explicitly marked otherwise. They describe intended behaviour and proposed contracts. They are not evidence that code, endpoints, migrations, carrier integrations or production controls already exist.

## Document ownership

Keep these documents updated in the same pull request as changes to the relevant implementation. If code and documentation disagree, raise the discrepancy and resolve it; do not silently treat an aspirational document as implemented behaviour.


## Expanded engineering blueprint

- [Original research audit](research/ORIGINAL_RESEARCH_AUDIT.md) — findings, source paths and unverified claims.
- [Source links and bibliography](research/SOURCE_LINKS_AND_BIBLIOGRAPHY.md) — upstream Odoo, OCA, Android and provider references.
- [Reference architecture](architecture/REFERENCE_ARCHITECTURE.md) — trust boundaries, ownership, invariants and deployment modes.
- [Decision records](architecture/DECISION_RECORDS.md) — principal architectural choices.
- [PWA-to-native parity matrix](native/PWA_TO_NATIVE_PARITY_MATRIX.md) — Warehouse/Rider counterpart for each capability.
- [Android implementation blueprint](native/ANDROID_IMPLEMENTATION_BLUEPRINT.md) — package boundaries, offline architecture and security.
- [Risk Firewall specification](domain/RISK_FIREWALL_SPEC.md) — pre-dispatch assessment and address intelligence.
- [Operational workflows](workflows/OPERATIONAL_WORKFLOWS.md) — Warehouse and Rider journeys.
- [Integration contract design](api/INTEGRATION_CONTRACTS.md) — proposed command catalogue, not existing routes.
- [Quality and parity plan](quality/DELIVERY_AND_PARITY_TEST_PLAN.md) — workflow, device and security release gates.
- [Deployment and operations](operations/DEPLOYMENT_AND_OPERATIONS.md) — hosting, tenant routing and CI/CD.

## Implementation status

The initial addons/forwarder_pwa_ops scaffold implements a fail-closed pre-dispatch risk gate and a queue/staging action. External Risk Firewall, carrier, WhatsApp and native Android integrations are not implemented. See [addon README](../addons/forwarder_pwa_ops/README.md) for exact boundaries.
