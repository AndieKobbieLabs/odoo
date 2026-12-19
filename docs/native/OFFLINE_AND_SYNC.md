# Offline operation and synchronisation

## Goal

Support explicitly defined warehouse and rider tasks during intermittent connectivity without pretending that all server-side decisions can be made offline.

## Local data

Cache only the minimum records required for assigned work: shipment reference, permitted recipient/contact details, delivery instructions, item/parcel identifiers, current workflow state, risk summary and necessary configuration. Apply expiry and remote revocation where possible.

Use Room for structured local data and a durable outbox for pending commands. Store evidence in protected app-private storage until upload acknowledgement.

## Command outbox

Each command should include:

- stable UUID/idempotency key;
- user and device reference;
- server-issued tenant/workspace context;
- aggregate/shipment reference;
- command type and schema version;
- local creation timestamp;
- expected server version where applicable;
- payload and evidence references;
- retry count and last error.

## Sync lifecycle

queued → uploading → acknowledged, or conflict / retryable failure / permanent failure.

Use WorkManager for deferrable background work, with foreground execution only for user-visible large uploads or tasks requiring immediate progress. WorkManager is not a guarantee of exact-time execution.

## Conflict policy

Do not use last-write-wins for operationally significant data such as dispatch state, address confirmation, assignment or POD. Server validates expected version and state transition. Return conflict details and offer a resolution workflow.

## Offline permissions

Offline access is bounded by the last successful authorisation and cached assignment. Define what happens when a user is removed from a tenant while a device is offline. Sensitive commands should require a fresh server check before finalisation.

## Evidence upload

- compress images to a documented quality/size target while preserving evidential usefulness;
- retain original capture metadata as policy allows;
- checksum uploads;
- support retry/resume;
- avoid duplicate attachments;
- mark upload pending until server acknowledgement;
- do not mark POD fully submitted merely because a local file exists.

## User experience

Always show offline/online state, queued command count, last successful sync, failed items and conflicts. Provide retry and escalation actions. Do not use a green checkmark for locally queued but unacknowledged work.
