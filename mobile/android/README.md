# Native Forwarder Operations for Android

This is a native Kotlin/Jetpack Compose application. It is not a WebView or a TWA. The original Odoo PWA remains in the repository as the source for workflow and visual parity.

## Current implementation

- HTTPS Odoo JSON-2 client with per-user API key.
- Android Keystore AES-GCM encrypted API-key storage.
- Company-scoped workspace selection and company branding.
- Role-aware Warehouse and Rider modes.
- Transfer list/detail with recipient phone and door access information.
- ML Kit barcode scan for exact outgoing transfer references.
- CameraX POD photo capture, optional GPS and private Odoo attachment upload.
- Rider delivery outcome actions: delivered (subject to company POD requirement) and no-answer.
- Room company-scoped transfer list cache and mutation outbox.
- WorkManager one-shot and periodic replay for address-assessment requests.

## Current offline boundary

The app can show a cached transfer list when disconnected and queue an address-assessment command for replay. Transfer detail hydration, POD capture/upload, recipient verification, carrier preview, outcome submission and stock completion still require connectivity. There is no general-purpose conflict-resolution engine or local-first workflow parity yet.

## Build

The CI workflow provisions JDK 17, Gradle 8.13 and Android SDK 36, then runs:

```bash
gradle :app:assembleDebug
```

Local development requires Android SDK 36 and a compatible JDK/Gradle toolchain.

## Required before production

- Add a secure authentication/session renewal experience and explicit disconnect/revoke workflow.
- Add native signature drawing and evidence upload.
- Add FCM registration and push delivery infrastructure.
- Complete offline detail hydration, command coverage, retry UX, conflict handling and encryption-at-rest review.
- Add barcode mappings for package, consignment and carrier labels only after confirming their authoritative Odoo models/fields.
- Add native screen-by-screen parity review against the retained PWA, including screenshots, accessibility and device-size matrix.
- Add emulator/device tests, performance profiling and penetration testing.
- Implement iOS as a separate native client against the same Odoo API contract.
