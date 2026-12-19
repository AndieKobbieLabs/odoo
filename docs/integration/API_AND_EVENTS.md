# API and event contracts

## Principles

The native client communicates with Odoo through authenticated, versioned, narrow commands and queries. It must not receive unrestricted model access or rely on private Owl frontend internals as a stable API.

Prefer a documented addon controller or service layer. Odoo JSON-RPC may be used where appropriate, but define stable payloads and authorisation independently of the web client.

## Proposed command/query groups

| Group | Examples |
|---|---|
| Session/workspace | resolve workspace, authenticate, fetch capabilities |
| Work queue | list assigned warehouse tasks or rider stops |
| Shipment | fetch detail, scan/identify, update permitted operational fields |
| Risk | request assessment, retrieve decision and reason codes |
| Recovery | create/cancel recovery request, retrieve status |
| Carrier | validate address, generate label, retrieve validation |
| POD | submit attempt, upload evidence, retrieve verification |
| Sync | submit command batch, query acknowledgements and conflicts |

These are conceptual operations, not implemented endpoint paths.

## Example command envelope

```json
{
  "schema_version": "1",
  "command_id": "client-generated-uuid",
  "tenant_id": "server-resolved-tenant",
  "device_id": "registered-device-reference",
  "occurred_at": "2026-01-01T10:00:00Z",
  "command_type": "shipment.record_delivery_attempt",
  "aggregate_id": "server-shipment-reference",
  "expected_version": 12,
  "payload": {
    "outcome": "delivered",
    "evidence_refs": ["upload-reference"]
  }
}
```

The client must not be trusted to choose an arbitrary tenant. Server resolves tenant from the authenticated membership and validates any requested workspace switch.

## Idempotency and concurrency

- Every mutating client command has a stable idempotency key.
- Server stores command result for deduplication.
- Use expected version or equivalent concurrency precondition for state-changing operations.
- Duplicate retries return the original result rather than repeating side effects.
- Evidence upload has independent idempotency and checksum validation.
- Conflicts return structured reason and latest permissible state.

## Event envelope

```json
{
  "event_id": "server-generated-uuid",
  "event_type": "risk.decision.updated",
  "schema_version": "1",
  "tenant_ref": "server-scoped-reference",
  "aggregate_ref": "shipment-reference",
  "occurred_at": "2026-01-01T10:05:00Z",
  "correlation_id": "workflow-reference",
  "payload": {
    "decision": "AMBER",
    "reason_codes": ["MISSING_ENTRANCE_DETAIL"],
    "policy_version": "policy-reference"
  }
}
```

## Error model

Return stable machine-readable codes, safe human-readable messages, retryability and correlation IDs. Never expose stack traces, credentials or cross-tenant existence information to the mobile client.

## Contract governance

Store JSON Schemas or equivalent typed definitions alongside implementation. Add compatibility tests for native and server clients. Version breaking changes explicitly and support migration windows.
