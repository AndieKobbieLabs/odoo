# Delivery, workflow parity and quality plan

## Test layers
1. Odoo addon: dispatch gate, authorised override, stale risk, company isolation, audit and idempotency.
2. API contracts: schema, auth, tenant boundaries, versioning, replay and error mapping.
3. Native unit tests: ViewModels, reducers, validators, repositories and outbox.
4. Room migrations and logout purge.
5. WorkManager: offline, backoff, auth expiry, process death, duplicate delivery and conflict.
6. Compose UI: navigation, touch targets, swipe threshold, dialogs, loading/empty/error and accessibility.
7. Device: camera denial, rotation/process recreation, GPS unavailable, low storage, notifications and background limits.
8. End-to-end: warehouse to dispatch; rider to attempt/POD; AMBER WhatsApp resolution; offline capture/sync.
9. Security: IDOR, cross-company access, forged role, webhook replay/signature failure, secret leakage, attachment access.
10. Visual parity: screenshots at defined devices/densities and documented tolerance.

## Release gates
No dispatch bypass except authorised audited override; no cross-tenant records/attachments; duplicate commands/webhooks create no duplicate effects; every queued mutation ends acknowledged/rejected/review; evidence remains until durable acknowledgement; every PWA route/interaction/workflow has a native mapping; critical journeys pass on physical devices; accessible content descriptions, scalable text, contrast and touch targets; telemetry excludes secrets, precise addresses and recipient PII.

## Evidence record per capability
PWA route + screenshot; native route + screenshot; interaction list; state transition; server side effect; offline behaviour; device capability; test ID; deviations; reviewer/date.
