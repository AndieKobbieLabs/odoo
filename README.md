# Odoo 20 Community — AndieKobbieLabs distribution

[![Odoo 20](https://img.shields.io/badge/Odoo-20.0-875A7B)](https://github.com/odoo/odoo/tree/20.0)
[![Documentation](https://img.shields.io/badge/docs-native%20operations%20architecture-blue)](docs/README.md)

This repository is based on the Odoo 20 Community source tree. The upstream Odoo project is a suite of integrated, open-source business applications. This distribution documents an additional product direction: a native mobile operations client for cross-border forwarders, backed by Odoo and a dedicated Forwarder integration addon.

> **Architecture in one sentence:** Native Android is the operational interface for warehouse staff and riders; Odoo 20 is the system of record and business platform; the Forwarder domain services prevent address, carrier-compliance and delivery-location failures before dispatch and learn from delivery outcomes.

## Product architecture

```text
                         PEOPLE
       Warehouse / dispatch staff       Riders / drivers
                    \                     /
                     \                   /
                NATIVE OPERATIONS APP
        One Android app; role-aware experiences
          Warehouse mode     Rider mode
                     |
          HTTPS API / authenticated RPC
                     |
       ODOO 20 + forwarder_pwa_ops ADDON
       System of record, workflows, integration
                     |
       FORWARDER INTELLIGENCE SERVICES
       Risk Firewall | Carrier rules | Address recovery
       Door intelligence | WhatsApp | POD verification
                     |
        Carriers / recipients / external systems
```

The mobile application is not a WebView wrapper and does not require warehouse staff or riders to operate the Odoo PWA. It is a separately built native client. The existing Odoo web/PWA code is retained as source material, a web access path where useful, and a reference for porting and parity; it is not the native app's runtime UI.

## The problem we solve

Cross-border shippers and regional forwarders lose time and margin when human, landmark-based addresses are forced into rigid carrier schemas and digital postcodes that do not identify the actual delivery door. The resulting failures include rejected or truncated labels, manual WhatsApp address chasing, failed first attempts, re-delivery, carrier correction charges and poor visibility into the reason a shipment was held.

The product moves address quality and carrier compatibility checks **before dispatch**, recovers missing details with the recipient through WhatsApp, stores confirmed door-level intelligence, and gives operations staff and riders native tools to execute and evidence the delivery.

Initial customer focus: independent and regional cross-border forwarders, parcel consolidators and 3PLs, particularly UK-to-West-Africa corridors. Validate all market-size, fee and performance claims with customer data before using them as general market facts.

## The three product layers

### 1. Native Android Operations App

One installable native application with two role-aware modes:

- **Warehouse mode:** inbound parcels, receiving, barcode identification, exception triage, address-risk status, picking/packing hand-off, dispatch readiness and carrier label execution.
- **Rider mode:** assigned stops, parcel verification, recipient contact context, navigation hand-off, delivery attempts, proof of delivery, failed-delivery reasons and exception capture.

The same app shell, identity, design system, local data layer and sync engine serve both modes. Role and server-side permissions determine which mode, records and actions are available. This is not two separately maintained applications.

The target Android implementation is Kotlin + Jetpack Compose, with native platform integrations such as CameraX, Room, WorkManager, Android notifications/FCM and location APIs. The exact SDK versions and Google AI Studio capabilities must be verified against the build environment at implementation time. Google AI Studio is a code-generation/prototyping workbench, not the production backend or source of truth.

### 2. Odoo 20 + `forwarder_pwa_ops`

Odoo remains the authoritative business system for users, companies/tenants, partners, stock pickings, stock move lines, attachments, activities, messages and operational audit history.

The proposed `forwarder_pwa_ops` addon is the Odoo-side integration and domain layer. It should provide structured shipment risk fields, state transitions, access rules, server-side validation, API/RPC contracts, carrier configuration, WhatsApp integration hooks, durable queues and audit events. It must not become a second mobile UI framework or require the native app to render Owl screens.

The Odoo web client and PWA remain in the repository. Existing Owl components, layouts, CSS tokens, route definitions and interactions are reference material for the native port. A web interface may remain useful for desktop administration or optional browser access, but it is not a dependency for Warehouse or Rider operations.

### 3. Risk Firewall + Address Intelligence

This is the differentiated product layer:

- **Risk Firewall:** assess address completeness, consistency, recipient contactability and carrier constraints before dispatch.
- **Carrier rules:** convert a confirmed address into carrier-compatible fields and lines, enforce length/format/mandatory-field rules, and preserve the original submitted address.
- **WhatsApp recovery:** ask recipients for missing or ambiguous details through an approved WhatsApp Business integration; capture structured responses and consent/interaction evidence.
- **Door intelligence:** maintain verified delivery-point details such as GPS pin, entrance/gate, floor/unit, landmark, recipient instructions and confidence/provenance.
- **POD and outcome feedback:** capture evidence natively, verify asynchronously, and feed delivery outcomes back into address quality and risk decisions.

## Key design principles

1. **Native-first operations:** Warehouse and Rider use native screens. No mandatory PWA or WebView runtime.
2. **Odoo as system of record:** do not fork business truth into a disconnected mobile database.
3. **Offline-aware, not offline-magical:** persist supported work locally, show sync state, use idempotent commands and reconcile conflicts explicitly.
4. **Async risk verification:** capturing POD must not depend on a synchronous external risk call. Queue verification and make pending/cleared/flagged states visible.
5. **Fail closed at dispatch boundaries:** do not print/manifest a carrier label or dispatch a parcel when required validation is unresolved, unless an authorised override is recorded.
6. **Tenant isolation:** branding is not isolation. Every query, command, attachment and event must be scoped and authorised server-side.
7. **Evidence and provenance:** preserve original address input, normalised output, rule version, actor, timestamps, source and decision reasons.
8. **Parity is behavioural:** compare routes, states, interactions and business outcomes, not screenshots alone.
9. **Preserve upstream Odoo:** keep customisations in clearly named addons and avoid modifying core unless a documented, unavoidable reason exists.

## Documentation

| Document | Purpose |
|---|---|
| [Documentation index](docs/README.md) | Start here; map of the architecture docs |
| [Product brief](docs/product/PRODUCT_BRIEF.md) | Problem, users, scope, outcomes and non-goals |
| [System architecture](docs/architecture/SYSTEM_ARCHITECTURE.md) | Components, trust boundaries, runtime relationships |
| [Architecture decisions](docs/architecture/DECISIONS.md) | Native-first, Odoo boundary, async and tenant decisions |
| [Native app specification](docs/native/ANDROID_APP.md) | App shell, Warehouse/Rider modes and Android stack |
| [PWA-to-native port guide](docs/native/PWA_PORT_GUIDE.md) | How to use existing Odoo UI as a porting reference |
| [Workflow catalogue](docs/workflows/WORKFLOWS.md) | End-to-end warehouse, rider, recovery and POD workflows |
| [Risk Firewall](docs/domain/RISK_FIREWALL.md) | Risk states, dispatch gates and async verification |
| [Address and door intelligence](docs/domain/ADDRESS_INTELLIGENCE.md) | Address model, recovery and verified delivery points |
| [Carrier rules](docs/integrations/CARRIER_RULES.md) | Carrier profiles, label constraints and validation |
| [WhatsApp integration](docs/integrations/WHATSAPP.md) | Recipient recovery conversations and webhook handling |
| [API and event contracts](docs/integration/API_AND_EVENTS.md) | Native-to-Odoo contracts and idempotency |
| [Data model](docs/data/DATA_MODEL.md) | Proposed Odoo records, fields and relationships |
| [Security and tenancy](docs/security/SECURITY_AND_TENANCY.md) | Authentication, authorisation, secrets and isolation |
| [Offline and sync](docs/native/OFFLINE_AND_SYNC.md) | Local persistence, queues, retries and conflict handling |
| [Parity and testing](docs/quality/PARITY_AND_TESTING.md) | Route, interaction, workflow and device parity |
| [Deployment and operations](docs/operations/DEPLOYMENT.md) | Environments, observability, backup and release approach |
| [Implementation roadmap](docs/ROADMAP.md) | Phased delivery and acceptance gates |

## Repository status and implementation boundary

This branch now contains the first implementation increment, not merely a target architecture:

- `addons/forwarder_pwa_ops`: Odoo domain records, explicit Rider assignment, pre-dispatch risk state, assignment-triggered assessment queue, address/policy freshness gate, manager override wizard, carrier policy model, deterministic address preview, recipient verification queue, signed webhook callbacks, POD evidence/outcome records and an allowlisted native API facade.
- `services/risk-firewall`: standalone FastAPI deterministic assessment service with tenant-specific HMAC request/response signing and Docker packaging.
- `mobile/android`: Kotlin/Jetpack Compose application shell, Odoo-styled/tenant-branded theme, workspace/API-key connection, role-aware Warehouse/Rider transfer list, ML Kit transfer-reference scanner, CameraX POD photo capture with optional GPS, JSON-2 client, Android Keystore-encrypted API key storage, Room outbox schema and WorkManager replay for address-assessment commands.
- `.github/workflows`: Odoo addon installation/test workflow and Android Gradle build workflow.
- `docs/`: research audit, architecture, parity matrix, API contracts, security, deployment, carrier/WhatsApp and test documentation.

**This is an implementation scaffold, not a production release.** The Risk Firewall is a deterministic heuristic baseline with a signed Odoo adapter, not an ML model, geocoder or postcode resolver. Carrier policies require verified carrier-specific data. WhatsApp messages are queued but no Meta sender is connected. Native Android has initial CameraX photo capture, optional GPS and ML Kit transfer-reference scanning, but still needs signature drawing, FCM, full offline cache hydration, conflict resolution and verified screen-by-screen PWA parity. iOS is not implemented.

No Odoo module installation, Odoo test run, Android Gradle build or emulator/device test has been executed from this chat. The added CI workflows must run successfully and their failures must be resolved before merge. Custom product code remains isolated from Odoo core; all original Odoo PWA files remain in place.

## Upstream Odoo

- [Odoo 20.0 source](https://github.com/odoo/odoo/tree/20.0)
- [Odoo documentation](https://www.odoo.com/documentation/20.0/)
- [Odoo developer documentation](https://www.odoo.com/documentation/20.0/developer.html)

Review upstream licensing and notices before redistributing modified Odoo files. This repository's custom documentation does not change the licence of Odoo or third-party components.


## Engineering blueprint

- [Research audit](docs/research/ORIGINAL_RESEARCH_AUDIT.md)
- [Principal architecture](docs/architecture/REFERENCE_ARCHITECTURE.md)
- [PWA-to-native parity matrix](docs/native/PWA_TO_NATIVE_PARITY_MATRIX.md)
- [Native Android blueprint](docs/native/ANDROID_IMPLEMENTATION_BLUEPRINT.md)
- [Risk Firewall specification](docs/domain/RISK_FIREWALL_SPEC.md)
- [Source bibliography](docs/research/SOURCE_LINKS_AND_BIBLIOGRAPHY.md)
- [Forwarder addon implementation](addons/forwarder_pwa_ops/README.md)
- [Native Android project](mobile/android/README.md)
- [Integration contracts](docs/api/INTEGRATION_CONTRACTS.md)

The addon is an initial server-side scaffold, not a complete production integration. Provider APIs, Android app, offline sync, WhatsApp workflows and carrier adapters remain explicitly unimplemented.
