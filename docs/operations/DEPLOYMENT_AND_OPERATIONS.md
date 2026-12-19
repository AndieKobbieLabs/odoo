# Deployment and operations blueprint

## Odoo
Pin Odoo 20 commit and dependencies. Run behind TLS reverse proxy; restrict database manager/listing; set strong unique master password. Test encrypted backups/restores and point-in-time recovery where available. Separate environments/credentials. Least-privilege OS/database users. Restrict outbound network. Keep secrets in deployment secret store. Monitor queue lag, provider failures, webhook signature failures, risk assessment age and dispatch blocks.

## Tenant routing
Resolve canonical tenant from allowlisted hostname at trusted proxy boundary, then verify authenticated user membership. Reject unknown hosts/mismatched company context. For separate databases, host-to-database mapping belongs to trusted infrastructure. Never trust raw Host or mobile-supplied company ID alone.

## Android
Choose minimum API/device matrix from workforce inventory. Use managed distribution/Play internal testing and staged rollout. Provide remote logout/token revocation/cache purge. Define lost-device procedure and evidence retention. Keep app/API compatibility policy explicit.

## CI/CD
Odoo: lint, Python tests, addon install/upgrade against pinned commit, security scan.
Android: Gradle lint, unit/instrumented tests, dependency scan, protected signing.
Signing keys never enter repo or general artifacts. Generate SBOM/build provenance. Review AI Studio-generated code as production code.


## Risk Firewall deployment

The current service implementation lives in `services/risk-firewall`. Deploy it as a separate HTTPS service, not inside the Odoo web worker.

1. Build the service image from `services/risk-firewall/Dockerfile`.
2. Provision `RISK_FIREWALL_HMAC_SECRETS` as a secret-store JSON mapping of Odoo company IDs to tenant-specific HMAC secrets.
3. Expose only HTTPS through a trusted reverse proxy; restrict inbound access to the Odoo egress path where possible.
4. Configure each Odoo company with its HTTPS service URL and matching HMAC secret.
5. Create carrier/service policies and set carrier/service codes on outgoing transfers.
6. Verify health, request signing, response signing, queue retries and a synthetic GREEN/AMBER/RED test before enabling the company risk gate.
7. Monitor the Risk Assessment list for provider errors and retry exhaustion.

The service is deterministic and stateless. It does not persist requests, geocode addresses or call carrier APIs. Production deployment still requires secret rotation, rate limiting, metrics, alerting, network policy, backup/restore of Odoo assessment records and operational incident procedures.
