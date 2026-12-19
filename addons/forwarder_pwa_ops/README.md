# Forwarder Operations addon

Version: 20.0.1.1.0

This addon is an isolated Odoo 20 extension. It does not modify Odoo core and does not replace the existing PWA assets. The PWA remains available in the upstream tree as the visual/workflow reference; the native Android project is under `mobile/android`.

## Implemented in this branch

### Odoo domain and dispatch controls
- Extends outgoing `stock.picking` with explicit Rider assignment, carrier/service selection, risk state, assessment timestamp, policy version, address fingerprint and audited override metadata.
- Queues a risk assessment when outgoing stock is assigned, using an idempotency key and an immutable address snapshot.
- Requires a current GREEN verdict for the current address and current company policy version before validation and stock completion, when the company explicitly enables the risk gate.
- The company risk gate defaults to disabled to avoid unexpectedly blocking existing warehouse operations during addon installation. Enable it only after provider, carrier policy and exception procedures are validated.
- Address changes make the stored assessment stale; partner changes also reset the picking's cached risk decision.
- Adds a risk-manager-only override wizard with a mandatory reason, approver identity and timestamp.
- Adds risk assessment, carrier policy, recipient verification, WhatsApp outbox and webhook event models.
- Adds company-level workspace branding and WhatsApp feature toggle fields.
- Adds protected door-level fields to contacts.
- Adds POD evidence and delivery outcome records, with a rider-scoped API for photo/signature payloads and delivery-attempt outcomes.

### Address intelligence
- Deterministic baseline checks for missing/invalid phone, dummy/missing postcode, landmark phrases, carrier line overflow and configured PO Box rules.
- Carrier line normalisation with explicit overflow returned for human review. It does not silently discard clipped unit/floor/care-of information.
- Carrier policy records support company, carrier, service, max line length, encoding, PO Box allowance and phone requirement.
- No carrier policy means AMBER/manual review, not assumed carrier compatibility.

### Integration surfaces
- Allowlisted `forwarder.mobile.api` methods for role context, picking lists/details, assessment queueing, carrier preview and WhatsApp verification queueing.
- Signed HMAC callback endpoints for risk verdicts and recipient door confirmations.
- Timestamp tolerance and event-id ledger for basic replay protection.
- Provider-neutral WhatsApp outbox.

### Native Android scaffold
- Kotlin + Jetpack Compose project, Odoo-inspired design tokens, role-aware Warehouse/Rider modes and transfer list/detail.
- ML Kit barcode scanner for exact outgoing transfer references.
- CameraX POD photo capture with optional GPS and upload to Odoo.
- Odoo JSON-2 API interface and HTTPS-only bearer API-key client.
- API key encrypted with Android Keystore AES-GCM.
- Room cache/outbox schema and WorkManager replay for address assessment requests.

## Explicitly not production-complete

- Risk scoring service is a deterministic baseline, not a trained model, geocoder or postcode resolver. The Odoo-to-service adapter is implemented, but the service still needs deployed HTTPS hosting, tenant secret provisioning, monitoring and operational validation.
- Carrier policies must be entered and validated against each carrier's current official service documentation. No UPS/DHL/FedEx API is wired.
- WhatsApp messages are queued only. A Meta WhatsApp Business Cloud API/Flow sender, template approval, provider delivery callbacks, opt-in/consent handling and retry worker remain to be built.
- Signed callbacks currently share a configured HMAC secret. Per-provider secrets, key rotation, persistent replay-window enforcement, schema validation and rate limiting remain necessary before exposure.
- Native Android now has an initial CameraX POD photo capture flow with optional GPS and upload to Odoo. It still needs signature capture, barcode scanner, FCM, true offline cache hydration, conflict resolution, accessibility, screenshot parity and device tests.
- iOS is not implemented.
- No live Odoo database installation, Odoo test run, Gradle build or emulator test has been performed in this environment.

## Configuration required

- Configure each company's Risk Firewall HTTPS URL and tenant-specific HMAC secret. Configure the service's `RISK_FIREWALL_HMAC_SECRETS` mapping with the same company ID/secret pair.
- If using the separate inbound webhook routes, also set a distinct long random `forwarder.webhook_hmac_secret` system parameter for the trusted integration proxy.
- Set the company's WhatsApp Flow Name only after the Flow exists and has been approved.
- Configure a carrier policy for each company/carrier/service combination.
- Set each forwarder's risk policy version when policy changes; old assessments will then be stale.
- Leave the risk gate disabled during installation and pilot setup. Enable it per company only after end-to-end validation.
- Create role memberships for Warehouse, Rider and Risk Manager users.
- Keep Odoo API keys server-issued, least-privilege and revocable. Never embed service-account credentials in the Android app.

## Test

Run against the exact Odoo 20 checkout:

```bash
python odoo-bin -d forwarder_test -i forwarder_pwa_ops --test-enable --test-tags /forwarder_pwa_ops --stop-after-init --without-demo=all
```

The CI workflow in `.github/workflows/forwarder-addon-tests.yml` runs the focused addon suite. A green CI result is required before merge.
