# Address recovery and door intelligence

## Address layers

Do not collapse every address representation into one mutable string. Preserve distinct layers:

1. **Raw submitted address:** exactly what the shipper/merchant supplied.
2. **Normalised postal address:** cleaned and structured fields, with provenance.
3. **Carrier-safe address:** carrier-specific formatted output, generated from a selected profile.
4. **Delivery-point / door intelligence:** verified entrance and hand-off details that may not fit a postal label.
5. **Navigation location:** coordinates and optional route/map provider reference.

A GPS pin is not automatically a verified door. A geocoder result is not recipient confirmation. A carrier-safe label is not necessarily sufficient rider instruction.

## Proposed delivery-point attributes

- tenant/company and related partner/recipient;
- country, locality and postal/digital postcode where available;
- latitude/longitude and coordinate reference;
- entrance/gate/building identifier;
- floor, unit, wing or access point;
- landmark description;
- delivery instructions and safe-contact notes;
- source (recipient, driver, merchant, operator, provider);
- confirmation method and timestamp;
- confidence/verification status;
- valid-from/last-verified timestamps;
- correction and supersession history.

Sensitive access instructions and precise location data require restricted access and retention controls.

## WhatsApp recovery

WhatsApp is a recipient interaction channel, not the source of truth. Link each conversation to a shipment and tenant. Store provider message IDs and structured results. Ensure webhook authenticity, opt-in/template compliance and deduplication. Keep message content only as long as justified by operational, contractual and legal requirements.

Ask for specific missing details, not an unrestricted full address again when a narrower question will do. Provide a human escalation route.

## Confidence and verification

Suggested statuses:

- unverified;
- recipient-provided;
- operator-reviewed;
- driver-confirmed;
- independently verified;
- stale;
- disputed.

The exact taxonomy must be agreed before implementation. Confidence should be tied to evidence and source, not an unexplained AI score. A change to a door detail should create a new version or audit event rather than erase the old value.

## Reuse policy

Reuse a delivery point only when identity and location matching are strong enough. Avoid leaking one recipient's address notes to another recipient at the same building. Scope records by tenant and relationship, and make stale/conflicting data visible.
