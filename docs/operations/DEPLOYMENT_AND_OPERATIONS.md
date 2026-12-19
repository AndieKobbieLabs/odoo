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
