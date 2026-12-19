# Risk Firewall specification

## Purpose

The Risk Firewall identifies shipments that are incomplete, inconsistent, suspicious or incompatible with the selected carrier before dispatch. It should reduce avoidable manual intervention without hiding uncertainty or blocking field staff on synchronous external calls.

## Decision states

| State | Meaning | Expected action |
|---|---|---|
| GREEN | Required address and carrier checks pass under the active policy | Continue to carrier validation/dispatch readiness |
| AMBER | Recoverable missing or ambiguous information | Request clarification or authorised review; hold if mandatory |
| RED | Blocking policy/risk condition | Prevent dispatch; escalate |

The state is a decision under a specific policy/rule version, not a permanent truth about a recipient or location.

## Decision record

Proposed decision attributes:

- shipment/picking reference;
- tenant/company;
- decision state;
- stable reason codes and human-readable explanations;
- evaluated address version/hash;
- carrier profile and rule version;
- risk policy version;
- evaluated timestamp and evaluator identity;
- evidence/source references;
- expiry/reassessment trigger;
- override status, actor, reason and timestamp.

## Rule categories

1. Completeness: missing recipient name, phone, street/landmark or required locality.
2. Consistency: conflicting postcode, city, region or country values.
3. Carrier compatibility: prohibited PO Box, missing required phone, unsupported characters, excessive line length or mandatory field absent.
4. Delivery-point ambiguity: multiple candidate doors, missing entrance/floor or low-confidence location.
5. Operational risk: duplicate consignment, repeated failed attempts or unresolved exception.
6. Fraud/evidence review: suspicious or inconsistent POD signals, handled through a separate post-capture verification process.

Do not treat a low-quality geocode, an unusual address format or a landmark-based address as proof of fraud. Reasons must be explainable and reviewable.

## Dispatch gate

The server must enforce the configured gate when creating a label, manifesting or transitioning to dispatch. Hiding or disabling a button in the Android UI is not sufficient.

A policy may define which AMBER conditions can proceed with a documented override. RED conditions should require an explicitly authorised resolution path. All overrides must be attributable and auditable.

## Asynchronous POD verification

POD capture is a user operation; external risk verification is a separate process. On evidence submission:

1. Validate actor, shipment assignment and evidence metadata.
2. Persist evidence securely.
3. Record verification status as pending.
4. Enqueue an idempotent verification job.
5. Return acknowledgement to the native client.
6. Worker evaluates configured checks and updates clear/flag/failure status.
7. Flagged results create a review task and preserve evidence.

A signed message/HMAC may protect service-to-service messages, but HMAC alone does not provide identity, authorisation, replay protection or confidentiality. Use TLS, key rotation, timestamp/nonce or idempotency checks, scoped service credentials and audit logging.

## Failure handling

External timeout or outage must not silently turn a decision GREEN. Retain pending/failed status, retry safely, alert operations and provide a manual-review path. Avoid deadlocking rider evidence capture on this process.
