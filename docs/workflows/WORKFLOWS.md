# Operational workflow catalogue

This catalogue defines target workflows. Detailed field-level contracts must be aligned with the implemented addon and carrier/WhatsApp integrations.

## Shipment lifecycle (conceptual)

```mermaid
stateDiagram-v2
  [*] --> Received
  Received --> AssessmentPending
  AssessmentPending --> Green: acceptable
  AssessmentPending --> Amber: recoverable gap
  AssessmentPending --> Red: blocking risk
  Amber --> RecoveryPending
  RecoveryPending --> Reassessment
  Reassessment --> Green
  Reassessment --> Amber
  Reassessment --> Red
  Green --> CarrierValidated
  CarrierValidated --> ReadyToDispatch
  ReadyToDispatch --> InTransit
  InTransit --> PODSubmitted
  PODSubmitted --> VerificationPending
  VerificationPending --> Verified
  VerificationPending --> Flagged
  Verified --> Delivered
  Flagged --> ManualReview
  Red --> ManualReview
```

These are domain-level states; the implementation may map them to separate fields/state machines rather than one Odoo selection field.

## Workflow A — inbound parcel and pre-dispatch assessment

1. Shipment enters Odoo through an authorised integration or clerk entry.
2. Preserve the raw address exactly as received.
3. Associate shipment with tenant, customer, recipient and intended carrier profile.
4. Run deterministic completeness and carrier-compatibility checks.
5. Run configured risk rules and record a versioned decision with reason codes.
6. GREEN: permit carrier validation.
7. AMBER: open an address recovery task and hold dispatch if required information is mandatory.
8. RED: prevent dispatch and route to authorised review.
9. Record actor, source, timestamps, rule versions and any override.

Acceptance: a risky shipment cannot bypass a server-side dispatch gate by calling an endpoint directly.

## Workflow B — WhatsApp address recovery

1. Recovery service creates a conversation/session tied to a shipment and recipient.
2. Send a template or approved message through the configured WhatsApp Business provider.
3. Ask only for the missing/ambiguous information: location pin, entrance/gate, floor/unit, landmark clarification or contact confirmation.
4. Verify webhook signature and deduplicate provider message IDs.
5. Parse responses into proposed structured values; retain original message and provenance according to retention policy.
6. Ask for clarification if confidence is insufficient. Never silently promote an AI guess to verified.
7. Recipient confirmation creates a candidate address/door record.
8. Re-run Risk Firewall and carrier rules.
9. Close recovery only when the required conditions are satisfied or an authorised exception is recorded.

## Workflow C — warehouse exception triage

1. Clerk opens the native Warehouse queue.
2. Queue is filtered by the clerk's authorised company/location and operational assignment.
3. Cards show parcel reference, age, carrier, risk state, reason, recovery state and next action.
4. Clerk scans or searches a parcel to open detail.
5. Clerk may correct permitted operational fields, request recovery or escalate.
6. Any address change preserves before/after values and actor.
7. Dispatch readiness is computed server-side.

## Workflow D — carrier validation and dispatch

1. Select the tenant's configured carrier profile.
2. Validate mandatory fields, formats, character limits, prohibited values and line lengths.
3. Generate carrier-safe output without destroying the original human address.
4. Store validation result, profile/rule version and formatted output.
5. Block label generation/dispatch on unresolved hard failures.
6. Allow soft warnings only under explicit policy.
7. Record override actor, reason and expiry where overrides are allowed.

## Workflow E — rider delivery and POD

1. Assign eligible shipments/stops to a rider.
2. Rider syncs the assigned work and required delivery context.
3. Rider verifies parcel identity at hand-off and at delivery where configured.
4. Rider records attempt outcome and captures photo/signature/location evidence as policy permits.
5. App stores evidence locally if offline and enqueues an idempotent upload command.
6. Odoo records POD as submitted and verification as pending.
7. Async verification clears or flags evidence; flagged cases create a review task.
8. Inventory/delivery finalisation follows server policy; pending is not equivalent to cleared.

## Workflow F — offline operation and reconciliation

1. App downloads only the minimum authorised task data.
2. User performs supported offline actions.
3. Each command receives a stable client-generated idempotency key and local timestamp.
4. Outbox persists command and referenced evidence until server acknowledgement.
5. Sync retries with backoff and reports progress.
6. Server deduplicates commands and checks state/version preconditions.
7. Conflicts are surfaced for resolution; the client must not silently overwrite server state.
8. Evidence upload uses resumable/chunked handling where appropriate.

## Workflow G — address intelligence reuse

1. Delivery outcome and recipient confirmation update a candidate delivery point.
2. Store source, confirmation method, confidence, last verified timestamp and tenant scope.
3. Reuse only when recipient/property/entrance matching is sufficiently strong.
4. Show stale or conflicting information as unverified.
5. Keep correction history and allow authorised review/deletion under retention policy.
