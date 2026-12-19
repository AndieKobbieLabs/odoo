# Operational workflows

## Warehouse mode
1. Authenticate; obtain company, role, permissions and assigned work.
2. Load inbound/outbound queue and reference data; show sync freshness.
3. Scan parcel/picking; server resolves identifier and access.
4. Review quantities, package, address and exceptions.
5. Assign/stage; record discrepancy/damage evidence.
6. Request pre-dispatch address/risk assessment.
7. Triage GREEN/AMBER/RED with reason and assessment age.
8. AMBER: start recipient verification; do not dispatch.
9. RED: correct address or request authorised exception; do not dispatch.
10. GREEN: prepare carrier-compliant label/manifest.
11. Server validates risk freshness, stock state, assignment and idempotency.
12. Audit actor, timestamp, command and result.

## Rider mode
1. Authenticate; load assigned route/stops and minimum required data.
2. Review stop order, parcel IDs, address confidence and instructions.
3. Navigate using selected provider/Android intent.
4. Record arrival/attempt and permitted location.
5. Complete delivery or select structured failure outcome.
6. Capture photo/signature only when required and permitted.
7. Queue evidence/outcome offline; show pending state.
8. Sync idempotently; server validates assignment and transition.
9. Recipient recovery uses WhatsApp provider workflow; no recipient app install.
10. Delivery outcome feeds address intelligence; it does not bypass future risk checks.

## Separate state machines
Work state must map to actual Odoo stock transitions after source verification. Risk: unscored -> queued -> green/amber/red -> reassess/override. Evidence: captured-local -> queued -> uploading -> accepted/rejected/review. Sync: pending -> sending -> acknowledged/rejected/conflict. WhatsApp challenge: not-required -> pending -> verified/expired/failed. Do not replace native stock state semantics with a duplicate state machine.
