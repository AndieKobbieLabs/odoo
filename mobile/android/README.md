# Native Forwarder Operations Android client

Initial Kotlin/Jetpack Compose project scaffold for one installable app with Warehouse and Rider modes. This is not a WebView or TWA wrapper. Odoo's PWA remains in the repository as the visual and workflow reference.

## Included
- Odoo-inspired Compose theme tokens and risk status primitive.
- Warehouse/Rider mode selector shell.
- Odoo JSON-2 API interface for the allowlisted `forwarder.mobile.api` facade.
- Room cache and idempotent mutation outbox schema.
- Gradle project and environment-backed ODOO_BASE_URL BuildConfig value.

## Not yet implemented
- Workspace/API-key login and secure Android Keystore credential storage.
- Retrofit/OkHttp construction, JSON-2 authentication interceptor and error mapping.
- Repository/ViewModel and live picking list/detail screens.
- WorkManager replay worker, conflict resolution and outbox retry policy.
- CameraX POD, barcode scanning, GPS, maps hand-off and FCM registration.
- Screenshot-driven visual parity against the live Odoo PWA.
- Gradle build and emulator/device tests.

The API facade is a proposed contract. Validate JSON-2 serialization, API-key scope and access policy against the exact deployed Odoo 20 commit before shipping.
