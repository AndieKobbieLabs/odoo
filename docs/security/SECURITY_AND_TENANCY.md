# Security and tenant isolation

## Security objectives

Protect shipment, recipient, address, location, communication and POD data. Prevent cross-forwarder disclosure or mutation. Ensure that risk and carrier decisions cannot be bypassed by modifying the native client.

## Identity

- Use Odoo users or a documented identity provider integration.
- Prefer OIDC/OAuth2 authorisation code with PKCE for native public clients.
- Do not embed client secrets in APKs.
- Store tokens using Keystore-backed secure storage.
- Support token expiry, refresh rotation, revocation and device logout.
- Apply MFA/passkeys according to identity-provider capability and policy.

## Authorisation

- Enforce server-side groups, ACLs and record rules.
- Resolve tenant membership from authenticated identity.
- Validate every shipment, partner, attachment, carrier profile and delivery-point reference against tenant scope.
- Separate warehouse, dispatcher, rider, supervisor and administrator permissions.
- Do not trust role claims or tenant IDs supplied only by the client.
- Restrict bulk export and sensitive address/location access.

## Device and evidence

- Minimise cached personal data.
- Encrypt sensitive local data where appropriate and protect keys with Android Keystore.
- Use secure temporary storage for camera captures; remove temporary copies after acknowledged upload according to policy.
- Validate file type, size, checksum and content on the server.
- Apply access control to attachments and signed URLs.
- Avoid logging full addresses, phone numbers, tokens or evidence content.

## Integration security

- TLS for all network traffic.
- Secret manager/environment injection for provider credentials.
- HMAC/signature verification for supported webhooks, plus timestamp/replay protection.
- Idempotent webhook processing.
- Key rotation and least-privilege service identities.
- Rate limiting and abuse controls.
- Audit all administrative changes to carrier rules and risk policies.

## Privacy and retention

Define purpose, lawful basis, retention periods, data-subject handling, international transfer controls and deletion procedures for recipient data, GPS, WhatsApp messages, signatures and photographs. Retain only what is operationally and legally justified. Precise delivery locations and access notes should have stricter access and retention than ordinary shipment metadata.

## Threat scenarios to test

- Rider changes a shipment ID to access another tenant's record.
- A revoked device submits queued commands.
- A webhook is replayed or forged.
- A user alters a client-side risk state to GREEN.
- An attachment URL is shared across tenants.
- A duplicate command creates duplicate POD or stock movement.
- A carrier credential leaks into logs or APK resources.
- A stale offline command overwrites a newer dispatch state.
