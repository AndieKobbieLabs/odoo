# Integration contract design

## Principles
Versioned schemas; explicit allowlisted commands; server-side auth and tenant scope; idempotency key on mutations; optimistic concurrency; structured errors; pagination; bounded payloads; separate attachment upload. Generate OpenAPI/JSON Schema from implementation when possible.

## Logical command catalogue (not existing endpoints)
get_bootstrap: role/company/capabilities/theme/API version.
list_work: assigned warehouse/rider work.
get_work_item: authorised picking/stop detail.
scan_identifier: resolve parcel barcode.
stage_picking: warehouse staging request.
request_address_assessment: start pre-dispatch assessment.
resolve_address: corrected address/recipient evidence.
request_whatsapp_verification: initiate recipient challenge.
submit_dispatch: request dispatch after risk gate.
submit_delivery_attempt: record attempt/outcome.
upload_evidence: secure photo/signature upload.
register_device: register authenticated push token.

## Error taxonomy
AUTH_REQUIRED, AUTH_EXPIRED, FORBIDDEN, TENANT_SCOPE_DENIED, NOT_FOUND, VALIDATION_FAILED, STATE_CONFLICT, VERSION_CONFLICT, RISK_NOT_CLEARED, RISK_STALE, IDEMPOTENCY_REPLAY, RATE_LIMITED, PROVIDER_UNAVAILABLE, ATTACHMENT_TOO_LARGE, UNSUPPORTED_MEDIA, INTERNAL_ERROR.

## Proposed envelope
{
  "api_version": "v1",
  "command_id": "uuid",
  "aggregate": {"type": "stock.picking", "id": 123, "expected_version": "opaque"},
  "command": "submit_dispatch",
  "payload": {},
  "client": {"app_version": "x.y.z", "device_id": "opaque"}
}

Design only: no HTTP route is registered by this document.
