# Parity and testing

## Current test coverage

- Outgoing transfer dispatch blocked when risk is unscored.
- Queued assessment does not clear dispatch.
- Address changes stale an earlier GREEN assessment and block dispatch.
- Internal transfers are outside the forwarder outbound gate.
- Deterministic address tests cover line overflow, dummy postcodes, missing phone and landmark-led address text.
- Risk Firewall service tests cover clean addresses, dummy postcodes, missing phones, PO Box restrictions and overflow preservation.

## Required before merge

- Run Odoo module installation and focused tests on the exact Odoo 20 base commit.
- Verify Odoo 20 `ir.access.csv` import and all XML view external IDs in a real database.
- Test stock assignment, validation wizards, backorders, returns, multi-company, multi-warehouse and concurrent webhook deliveries.
- Verify the company rollout flag is disabled by default and the gate blocks only after explicit enablement.
- Run Gradle build and emulator tests for the native app, including CameraX permission/capture, optional GPS, ML Kit barcode recognition and POD upload.
- Verify JSON-2 auth, API-key scope, pagination, role checks and multi-company data isolation.
- Add carrier-specific golden fixtures and WhatsApp provider contract tests.
- Test offline mutation ordering, retry, idempotency, stale-data conflicts, process death and device reboot.
- Compare every PWA workflow and screen against native Android screenshots, touch targets, accessibility and device sizes.

No full PWA/native parity claim is made by the current scaffold.
