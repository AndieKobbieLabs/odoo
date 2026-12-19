# Carrier rules and label compatibility

## Purpose

Carrier rules transform validated shipment information into a carrier-specific label/manifest representation. They must be versioned and testable; do not scatter carrier conditionals through Android screens or generic Odoo views.

## Carrier profile

A proposed profile includes:

- carrier identifier and tenant scope;
- supported service/product;
- country/route coverage;
- required and optional fields;
- prohibited address types or values;
- per-field character limits and allowed character sets;
- line count and line length constraints;
- phone format requirements;
- postcode/region requirements;
- label format/API version;
- effective dates and rule version.

Exact constraints must come from the carrier's current technical specification or verified integration contract. Do not hardcode assumed universal limits.

## Validation result

Return structured errors and warnings:

- field/code;
- severity (blocking or warning);
- explanation;
- offending value reference (avoid leaking sensitive values in logs);
- rule/profile version;
- suggested correction where deterministic.

## Carrier-safe formatting

- Preserve the original address.
- Generate a separate carrier-safe projection.
- Do not truncate silently.
- Do not fabricate mandatory values.
- Keep door instructions separate when the label schema cannot represent them.
- Record the profile and formatter version used to generate a label.
- Revalidate when the address or carrier/service changes.

## Dispatch integration

A label/manifest command must re-run server-side validation against the current address version and carrier profile. Cached client validation is advisory only. If rules change after label generation, determine whether revalidation or label invalidation is required.
