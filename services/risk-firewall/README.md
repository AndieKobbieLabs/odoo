# Forwarder Risk Firewall service

Standalone deterministic baseline service for pre-dispatch address triage.

## Contract

- `GET /healthz`: health only.
- `POST /v1/assess`: signed JSON request; returns GREEN/AMBER/RED, reason codes, carrier-safe line candidates, overflow and policy version.
- HMAC input: `timestamp + "." + raw_request_body`.
- Request headers: `X-Forwarder-Timestamp`, `X-Forwarder-Signature: sha256=<hex>`.
- Response headers: `X-Forwarder-Timestamp`, `X-Forwarder-Signature`.

Set `RISK_FIREWALL_HMAC_SECRETS` to a JSON object mapping Odoo company IDs to tenant-specific secrets in the runtime secret store. `RISK_FIREWALL_HMAC_SECRET` is supported only as a single-tenant development fallback. Use HTTPS and rotate secrets. Do not log request bodies or phone/address fields.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export RISK_FIREWALL_HMAC_SECRET='replace-with-a-long-random-secret'
uvicorn app.main:app --reload --port 8080
pytest
```

## Scope boundary

This is a deterministic heuristic baseline, not a machine-learning model, geocoder, postcode database, carrier API or WhatsApp provider. It requires current carrier policy data supplied by Odoo. No customer PII should be used in test fixtures. The Odoo addon contains the outbound queue worker and verifies response signatures; the service still needs deployed HTTPS hosting, tenant secret provisioning, monitoring and integration testing before production use.
