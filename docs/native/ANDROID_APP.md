# Native Android Operations App

## Product shape

One installable Android app provides two role-aware experiences:

- **Warehouse mode** for receiving, scanning, triage, picking/packing hand-off and dispatch readiness.
- **Rider mode** for assigned deliveries, parcel verification, route/stop execution, POD and delivery exceptions.

The app shell, authentication, design tokens, networking, local database, sync engine, notifications and device abstraction are shared. Users do not install separate Warehouse and Rider apps. The authenticated role and server permissions determine available destinations and actions.

## Proposed technology

| Concern | Native implementation |
|---|---|
| Language | Kotlin |
| UI | Jetpack Compose |
| Design | Material 3 with mapped Odoo/Forwarder design tokens |
| Local persistence | Room |
| Background sync | WorkManager |
| Camera | CameraX |
| Barcode | CameraX analysis + selected barcode decoding library / supported hardware scanner intents |
| Location | Android location APIs, foreground service only where justified |
| Notifications | FCM and Android notification channels |
| Authentication | OIDC/OAuth2 with secure browser flow; Credential Manager/passkeys where supported |
| Networking | Typed HTTPS client with explicit API contracts |
| Secure storage | Android Keystore-backed token storage |
| Build | Gradle, Android SDK, CI-built APK/AAB |

Confirm library versions, Android minimum/target SDK and Google AI Studio's current Android project support at implementation time. Do not assume AI Studio can replace a local/CI Gradle build.

## App structure

Suggested modular package layout:

```text
app/
  core/
    design/
    navigation/
    auth/
    network/
    database/
    sync/
    permissions/
    device/
    notifications/
    audit/
  feature/
    home/
    warehouse/
      receiving/
      scan/
      triage/
      picking/
      dispatch/
    rider/
      assignments/
      stop_detail/
      navigation/
      pod/
      exceptions/
    shared/
      shipment_detail/
      chatter/
      attachments/
      risk_status/
      address_confirmation/
  data/
    repository/
    remote/
    local/
  domain/
    model/
    usecase/
```

This is a proposed package structure, not a claim that the Android project already exists in this repository.

## Warehouse mode

Primary routes/screens:

1. Workspace and shift overview.
2. Inbound/expected shipments.
3. Receive and identify parcel.
4. Barcode scan and manual lookup fallback.
5. Exception/risk triage queue with GREEN, AMBER and RED explanations.
6. Shipment detail with original and normalised address.
7. Pick/pack or staging tasks where applicable to the configured operation.
8. Carrier validation and label readiness.
9. Dispatch hand-off and completion.
10. Offline queue and sync-conflict resolution.

Warehouse mode should make exception reason, next action, owner and dispatch impact immediately visible. It must not silently overwrite recipient-provided address data.

## Rider mode

Primary routes/screens:

1. Rider sign-in and assigned work.
2. Stop list and stop detail.
3. Parcel/consignment verification.
4. Recipient and delivery instructions.
5. Navigation hand-off to a configured maps app or approved in-app navigation provider.
6. Arrival and attempt status.
7. POD photo capture, signature and optional GPS evidence.
8. Delivered, recipient unavailable, access issue, address issue and other configured outcomes.
9. Async verification status and follow-up actions.
10. Offline outbox and retry state.

Rider mode must not require a synchronous call to the Risk Firewall before the rider can record an attempt or capture evidence. Server policy determines what final stock/dispatch state can be committed while verification is pending.

## Shared components

- Tenant/workspace selection and branding.
- Role-aware navigation and deep links.
- Shipment and recipient summary.
- Risk badge with reason codes and action guidance.
- Address display separating raw, normalised and verified door data.
- Barcode scanning surface.
- Camera/evidence capture.
- Signature pad.
- Chatter/message timeline where appropriate.
- Offline/sync status and retry controls.
- Confirmation, error, loading and empty states.
- Accessibility semantics, large touch targets and screen-reader labels.

## Authentication and session

Authenticate against the configured Odoo identity boundary. Support OIDC/OAuth2 where configured; use browser-based authorisation with PKCE for public native clients. Never embed a client secret in the APK. Store refresh credentials using Keystore-backed protection, rotate/revoke sessions and support device logout. Passkeys are an enhancement only where the identity provider and Android Credential Manager flow support them.

## Accessibility and field ergonomics

Design for outdoor use, gloves where relevant, one-handed interaction, variable lighting and intermittent connectivity. Do not rely on colour alone for risk states. Provide haptics/audio as optional feedback, not the only feedback. Support font scaling and clear focus order.
