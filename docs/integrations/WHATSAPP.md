# WhatsApp recipient recovery

## Current implementation

- AMBER-only verification requests can be created from the allowlisted native API.
- Company must have WhatsApp enabled.
- Recipient phone and Flow name must be configured.
- A verification record and provider-neutral outbox row are created.
- A signed callback endpoint accepts door confirmation data and updates the linked partner's door-level fields.

## Not implemented

The outbox is not a WhatsApp sender. No Meta Cloud API credentials, templates, Flow publishing, message sending, delivery status callback, opt-in evidence, opt-out handling or retry worker is wired. The provider must be selected and configured before the queue is drained.

## Consent and privacy

Only message recipients where the forwarder has a lawful basis and appropriate notice/consent. Keep message content minimal. Do not send full addresses or sensitive notes unnecessarily. Provide opt-out handling and retention rules. Keep provider tokens on the server, never in Android.
