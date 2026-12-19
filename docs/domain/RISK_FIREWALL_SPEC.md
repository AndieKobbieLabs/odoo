# Risk Firewall and Address Intelligence

## Purpose
Detect incomplete, ambiguous or carrier-incompatible addresses before dispatch. The firewall is pre-dispatch. POD and failed-delivery outcomes are feedback for address/door intelligence.

## Decision states
UNSCORED: no current assessment; blocked.
QUEUED: assessment requested; blocked.
GREEN: current address snapshot and policy version cleared.
AMBER: recipient confirmation/additional evidence required; blocked.
RED: known high risk/incompatible address; blocked pending correction or authorised exception.

Persist assessment time, address fingerprint/version, policy version, reason codes, source and correlation ID. Confidence is optional and only meaningful if the selected engine defines it.

## Address outputs
Normalised postal address; component confidence; building/unit/door/access-point distinction; digital postcode/door identifier if supported by selected provider; carrier-safe lines generated under actual carrier/service/country constraints; coordinates with accuracy/provenance; correction history.

The transcript's 35-character line limit is a research hypothesis, not a universal rule. Configure per carrier after checking official specifications.

## Dispatch invariant
Dispatch requires current GREEN for the current address snapshot and policy version, with no unresolved blocker, or an authorised risk manager override with mandatory reason and audit. Override never erases original verdict.

## WhatsApp recovery
AMBER creates an opaque expiring challenge. A selected WhatsApp Business provider sends an approved template/interactive flow. Validate provider signature, challenge, expiry and replay; record confirmation; re-assess. Never expose challenge secrets in chatter or push notifications.

## Outcome feedback
Capture first-time success, wrong door, inaccessible entrance, carrier correction/surcharge and recipient unavailable with provenance. Feed intelligence service under legal basis/retention policy. A failed attempt must not silently rewrite canonical address.

## Not implemented
No external risk endpoint, HMAC header, webhook URL, carrier API or WhatsApp provider contract is assumed or implemented here.


## Implemented service and adapter

The repository now includes `services/risk-firewall`, a standalone FastAPI service with a deterministic baseline engine, tenant-specific HMAC request/response signatures, health endpoint, Dockerfile and unit tests. Odoo's scheduled assessment worker posts queued assessments to each company's configured HTTPS endpoint, verifies response timestamp/signature/request correlation, and retries failures with bounded exponential backoff.

This is not an ML model or an external geocoding/postcode source. No live deployment, tenant secret provisioning or production monitoring has been completed. Carrier rules must be populated per service before the risk gate is enabled.
