# Native Android implementation blueprint

## Package boundaries
app (application/navigation/DI); core-design-system (Odoo-derived tokens/components); core-model (immutable DTO/domain types); core-network (auth/TLS/error mapping); core-database (Room entities/DAOs/migrations); core-sync (outbox/WorkManager/conflicts); feature-auth; feature-warehouse-home; feature-picking; feature-exceptions; feature-rider-home; feature-stop; feature-address-verification; feature-risk; feature-POD; feature-communication.

Start with a single Gradle app module if AI Studio generates a simpler project. Preserve package boundaries; split modules only when justified.

## Technology
Kotlin, Jetpack Compose, Navigation Compose, custom Material 3 theme, Room, WorkManager, CameraX, Android location APIs, FCM if configured, one HTTP client (Retrofit/OkHttp or Ktor), one serialization library. Use Keystore-backed protection for tokens/secrets. Avoid unnecessary framework complexity.

## Layering
Compose screen -> ViewModel -> use case -> repository -> local/remote source. Screens render immutable UI state. ViewModels do not call Odoo directly. Client validation improves UX; server repeats all security and business validation.

## Outbox envelope
Each command has command UUID, actor/device, aggregate type/id, expected version, command type, schema version, payload, created/expiry timestamps and state (pending/sending/acknowledged/rejected/conflict). Never queue arbitrary RPC method names. Server deduplicates command UUID and returns original result.

## Conflict policy
Reads: server wins. Counts/scans: merge only where domain permits. Assignment/dispatch/risk: server validates expected version/current state. Evidence: retain until durable acknowledgement and retry same evidence ID. Auth expiry pauses queue; never replay under another user.

## Security
TLS only; no secrets/PII in logs; authenticated tenant membership; minimise cached recipient PII; encrypted local storage where threat model requires; logout purge; point-of-use permissions; redacted crash telemetry. Certificate pinning only with rotation plan.

## Release
AI Studio source is a starting point. Export source, commit to GitHub, run lint/tests/dependency scan/instrumented tests and reproducible Gradle build. Signing keys stay in protected signing infrastructure, never repository or general artifacts. Debug/release configs are separate; stage through internal testing.
