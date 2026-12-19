# Deployment and operations

## Environments

Maintain separate development, test/staging and production environments. Use synthetic or appropriately anonymised data outside production. Keep carrier and WhatsApp sandbox credentials separate from production credentials.

## Odoo deployment

- Pin the Odoo 20 source revision.
- Install only required Community addons and the custom Forwarder addon.
- Use PostgreSQL with tested backup/restore.
- Terminate TLS at a maintained reverse proxy.
- Configure trusted proxy headers and secure cookies.
- Disable database listing in production where appropriate.
- Keep secrets outside the repository and container image.
- Apply least-privilege database and filesystem permissions.
- Monitor Odoo workers, scheduled jobs, queue depth and database health.

## Background processing

Risk reassessment, WhatsApp sends/webhooks, carrier calls, evidence verification and reconciliation should use durable jobs with retry limits, dead-letter/manual-review handling and idempotency. The exact queue implementation is a deployment decision and must be load-tested.

## Android distribution

Build signed APK/AAB artifacts in a controlled CI environment. Protect signing keys in a secure signing service or protected CI secrets. Separate debug, internal testing and production application IDs/configuration as appropriate. Define update, rollback and minimum supported app version policies.

## Observability

Track:
- API latency and error rates;
- command outbox age and sync failures;
- carrier validation failures by rule/profile;
- Risk Firewall decision counts and latency;
- WhatsApp delivery/reply/recovery rates;
- pending/flagged POD age;
- queue retries and dead-letter counts;
- authentication and authorisation failures.

Use correlation IDs across Android command, Odoo record, integration job and provider request. Avoid logging personal data or credentials.

## Backup and recovery

Back up PostgreSQL, filestore/attachments, configuration and required integration state. Test restore procedures, RPO/RTO and evidence-file consistency. Define retention and deletion behaviour across backups and logs.

## Operational runbooks

Create runbooks for:
- carrier API outage;
- WhatsApp provider outage;
- stuck risk assessments;
- evidence upload backlog;
- offline device lost/revoked;
- database restore;
- signing-key rotation;
- tenant offboarding and data export/deletion.
