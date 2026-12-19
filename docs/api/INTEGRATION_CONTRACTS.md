# Native integration contracts

These are the allowlisted native-client commands currently represented by the `forwarder.mobile.api` Odoo model. They are intended to be called through Odoo 20 JSON-2 with a per-user API key over HTTPS. They are not a generic unrestricted model-RPC contract.

| JSON-2 route | Purpose | Permission |
|---|---|---|
| `POST /json/2/forwarder.mobile.api/get_my_operations_context` | User, company and role capabilities | Authenticated user |
| `POST /json/2/forwarder.mobile.api/list_my_pickings` | Paginated outgoing transfers by mode | Warehouse or Rider group |
| `POST /json/2/forwarder.mobile.api/get_picking_detail` | One authorised transfer and recipient address | Existing stock access + company membership |
| `POST /json/2/forwarder.mobile.api/queue_address_assessment` | Idempotently queue a risk assessment | Warehouse group |
| `POST /json/2/forwarder.mobile.api/preview_carrier_address` | Deterministic local address/carrier preview | Existing stock access + company membership |
| `POST /json/2/forwarder.mobile.api/start_recipient_verification` | Queue a WhatsApp Flow verification request | Warehouse group, AMBER state, enabled company |

## Security rules

- The client never supplies an authoritative company boundary; company membership is derived from the authenticated Odoo user.
- Every picking lookup is constrained to the user's allowed companies and outgoing transfers.
- Role capability is checked server-side on every role-specific command.
- Pagination is bounded to 100 rows.
- The native client must not call arbitrary model methods or use a shared administrator key.
- API keys must be unique per user/device or operational identity, least-privilege and revocable.

## Risk callback

`POST /forwarder/v1/risk/callback`

Required JSON fields: `event_id`, `company_id`, `assessment_id`, `status`, `policy_version`. Optional verdict fields include `confidence`, `reason_codes`, `carrier_safe_lines`, `digital_postcode`, and `provider_reference`.

Headers:
- `X-Forwarder-Timestamp`: Unix timestamp in seconds.
- `X-Forwarder-Signature`: `sha256=<hex HMAC-SHA256>`.

Signature input is `timestamp + "." + raw_request_body`. The current implementation uses Odoo system parameter `forwarder.webhook_hmac_secret` and a five-minute timestamp window. This callback secret is separate from the per-company Risk Firewall service secret used by the synchronous queue worker. This is a scaffold: add provider-specific key rotation, rate limiting, durable replay protection and strict payload schemas before production.

## Recipient confirmation callback

`POST /forwarder/v1/recipient/confirmation`

Required fields: `event_id`, `company_id`, `verification_id`, `challenge_ref`, `latitude`, `longitude`. Optional: `gate`, `floor`, `unit`, `care_of`.

The signed callback correlates to a queued/sent verification, checks expiry and coordinate ranges, then writes door-level data to the linked partner. The current WhatsApp outbox does not send messages; a provider worker must be implemented before this callback can be reached through an actual WhatsApp Flow.

## Idempotency

- Assessment requests use a company-scoped idempotency key.
- Webhook event IDs are unique per company.
- Offline native mutations must preserve their idempotency key across retries.
- A successful HTTP response is not proof of delivery; commands are acknowledged only after Odoo returns success.


## Risk Firewall service request

Odoo sends `POST {company.forwarder_risk_service_url}/v1/assess` from the scheduled queue worker. Payload includes tenant ID, idempotency request ID, policy version, address, phone, carrier/service and the selected carrier policy. Odoo signs the exact JSON body with the tenant secret. The service verifies the signature and signs the exact response body; Odoo verifies timestamp, signature, and request ID before applying the verdict.

The service's tenant secret map is configured through `RISK_FIREWALL_HMAC_SECRETS`. Never put this secret in Android or browser code.


## Rider execution commands

- `POST /json/2/forwarder.mobile.api/resolve_transfer_reference`: resolves exact outgoing transfer references only. Package/serial/label barcode semantics are not assumed.
- `POST /json/2/forwarder.mobile.api/submit_pod_evidence`: accepts JPEG/PNG up to 2 MB, validates base64 and file signature, checks Rider assignment, stores a private attachment, records SHA-256 and optional GPS.
- `POST /json/2/forwarder.mobile.api/record_delivery_outcome`: records delivered/failed/refused attempt outcomes and optional GPS. It does not validate/close the stock picking; stock completion remains a separate authorised Odoo operation.

Rider assignment uses the dedicated `stock.picking.forwarder_rider_id` field, not Odoo's generic `user_id` responsible field. The API validates the Rider group and company membership. A Rider cannot retrieve another Rider's transfer through Rider mode.
