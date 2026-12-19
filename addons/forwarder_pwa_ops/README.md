# Forwarder Operations addon

This initial addon increment implements a server-side pre-dispatch risk gate on outgoing stock pickings and a queue/staging action. It intentionally does not claim to call an external Risk Firewall provider.

## Implemented
- Risk state and assessment metadata fields on stock.picking.
- Address fingerprint over delivery partner address components.
- Invalidation of risk decision and override when delivery partner changes.
- Dispatch validation requires current GREEN assessment or complete override audit metadata.
- Risk manager group.
- Form view to inspect state and queue an assessment request.
- Internal method seam for a trusted integration adapter to apply a verdict.

## Not implemented
- Risk provider HTTP client, webhook controller, HMAC/signature verification, retry/dead-letter queue.
- Address normalisation, digital postcode, carrier-safe line generation or carrier rules.
- WhatsApp templates/flows, recipient challenge lifecycle or provider callbacks.
- Override approval wizard and reason capture UI.
- Native Android API, app, authentication contract, offline outbox or evidence upload.
- Multi-tenant record rules for new domain models (no new domain models are created in this increment).

## Important implementation note
The dispatch gate is deliberately fail-closed for outgoing pickings. Before deployment, test every Odoo 20 picking type, backorder/immediate-transfer wizard path, stock validation flow, multi-company case and integration that calls button_validate. The override metadata has no user-facing approval path yet, so overrides cannot currently be created through the UI.

Install only after running the addon install and regression suite against the exact Odoo 20 commit pinned by the deployment.
