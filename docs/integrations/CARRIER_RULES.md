# Carrier Rules

The addon now contains a company-scoped carrier policy model and deterministic address preview. Each policy is keyed by company, carrier code and service code, and carries max line length, encoding, PO Box allowance and phone requirement.

No carrier API or official carrier schema has been integrated. The example 35-character constraint from the original research is treated as a stress case, not a universal rule. Before activation, transcribe and test each carrier/service's current official label schema, field widths, allowed characters, phone rules and PO Box policy.

The formatter returns overflow separately. Human review is mandatory when the output would lose text; it must not silently truncate unit, floor, wing or care-of information. No label-generation hook is claimed implemented because carrier label generation is not provided by the generic stock picking model in a provider-independent way.
