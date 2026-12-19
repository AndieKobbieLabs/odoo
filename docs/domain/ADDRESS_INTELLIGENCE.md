# Address Intelligence

## Inputs

Address intelligence consumes the recipient's submitted street/address lines, locality, postal code, country and available telephone number, plus a company/carrier/service policy. It does not replace national postcode databases, maps or geocoding services.

## Current deterministic baseline

- Missing/invalid phone: RED when the configured carrier policy requires a phone.
- PO Box: RED when the selected carrier policy prohibits PO Boxes.
- Missing or known dummy postcodes: AMBER.
- Landmark-led address text: AMBER.
- Carrier line overflow: AMBER, with clipped remainder preserved for operator review.
- Missing carrier policy: AMBER/manual review.

The baseline uses conservative heuristics. It does not validate country-specific postal formats, phone-number allocation, map coordinates, GhanaPostGPS, Nigeria digital postcode formats or whether a recipient is physically at the door.

## Carrier-safe formatting

The formatter normalises whitespace and common dash characters, transliterates to ASCII only when the policy requires it, and returns:
- candidate carrier lines;
- overflow content not represented in the candidate line;
- a `requires_review` flag.

It never treats a 35-character default as a universal carrier rule. Configure each carrier and service from its current published specification. Do not print a label when overflow could remove unit, floor, wing or care-of details.

## Door-level intelligence

WhatsApp/rider/operator confirmation can store coordinates, gate, floor, unit, care-of contact, timestamp and verification source on the recipient partner. Treat this data as personal data: restrict access, define retention, support correction/deletion requests, and never expose it in broad chatter or logs.

## Next increment

Country-specific address validators, phone parsing, geocoding adapters, digital-postcode providers, duplicate-door matching, confidence calibration and delivery-outcome learning. All need explicit source/provider contracts and synthetic test fixtures before production claims.
