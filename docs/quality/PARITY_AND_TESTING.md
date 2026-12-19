# Parity and testing strategy

## Parity definition

Native parity is not a screenshot-only comparison. A feature is at parity only when its routes, role access, interactions, validation, state transitions, backend side effects, offline behaviour and failure handling meet the defined acceptance criteria.

## Parity dimensions

1. **Route parity:** all required screens and navigation destinations exist.
2. **Role parity:** Warehouse, Rider, dispatcher and admin permissions are enforced.
3. **Visual parity:** layout hierarchy, typography, spacing, colours, density and responsive intent are preserved where appropriate.
4. **Interaction parity:** taps, long press, swipe, scan, camera, signature, back navigation and deep links behave correctly.
5. **Workflow parity:** business process reaches the same valid backend outcomes.
6. **Data parity:** fields, validation, formatting and audit events are consistent.
7. **Offline parity:** supported operations queue and reconcile correctly.
8. **Native parity:** permissions, lifecycle, background execution, notifications, camera, GPS and device behaviour are tested on Android.

## Required test layers

- Unit tests for domain rules, formatting and state reducers.
- Odoo Python tests for access, constraints, dispatch gates and transitions.
- API contract tests for schemas, errors, idempotency and compatibility.
- Integration tests for WhatsApp/carrier adapters using sandbox or recorded fixtures.
- Compose UI tests for routes, semantics and interactions.
- Android instrumentation tests for CameraX, notifications, permissions and lifecycle.
- Offline/reconnect tests with airplane mode, process death and duplicate retries.
- End-to-end tests using synthetic tenants, shipments and recipients.
- Security tests for cross-tenant access and client-side tampering.

## Workflow acceptance examples

### Pre-dispatch gate

Given a shipment with a blocking carrier validation failure, when any authorised client attempts label generation or dispatch, then the server rejects the command with a stable reason code and records the attempt.

### WhatsApp recovery

Given an AMBER shipment with a missing entrance detail, when a recipient confirms the entrance through an authenticated provider webhook, then the recovery session records provenance and triggers reassessment; it does not automatically mark the address verified unless the configured confirmation rules pass.

### Offline POD

Given an assigned rider with no connectivity, when the rider captures POD, then the app stores protected evidence and a durable outbox command. On reconnect, the command is submitted once logically, acknowledged by the server and enters pending verification.

### Tenant isolation

Given a user in tenant A, when they request a shipment, attachment or delivery point belonging to tenant B, then the server denies access without disclosing the foreign record.

## Release gate

Do not declare parity until the route/interaction/workflow matrix is complete, automated tests pass, physical-device tests are recorded, and all critical differences have an accepted disposition.
