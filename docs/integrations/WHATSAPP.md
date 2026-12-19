# WhatsApp recipient recovery integration

## Purpose

Use WhatsApp Business messaging to recover missing or ambiguous delivery details before dispatch. Recipients do not need to install the Forwarder application.

## Integration boundary

The addon/service owns conversation state and shipment linkage. A provider adapter owns message transport and webhook verification. The Android app displays operational status and permitted actions; it does not contain provider credentials.

## Conversation lifecycle

1. Create recovery request with tenant, shipment, recipient and missing-field reason codes.
2. Check contactability, applicable consent and approved template requirements.
3. Send through configured WhatsApp Business provider.
4. Receive provider webhook and verify signature/authenticity.
5. Deduplicate by provider message ID.
6. Associate response with the open recovery session.
7. Extract candidate structured values; request clarification if ambiguous.
8. Record recipient confirmation and provenance.
9. Re-run address and carrier validation.
10. Close, expire or escalate the request.

## Security and compliance

- Never expose provider access tokens in Android or browser code.
- Verify inbound webhook signatures and protect against replay.
- Apply tenant-scoped credentials and routing.
- Respect WhatsApp Business Platform policies, template rules and opt-in requirements.
- Minimise stored message content and define retention/deletion rules.
- Do not send sensitive internal risk explanations to recipients.
- Provide safe handling for wrong numbers, opt-outs, abusive content and unsupported languages.

## Operational states

Proposed states: not_required, queued, sent, delivered, replied, awaiting_clarification, confirmed, expired, failed, escalated. Distinguish provider delivery from recipient confirmation.
