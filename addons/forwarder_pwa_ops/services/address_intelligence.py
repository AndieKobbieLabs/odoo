import re
import unicodedata


DUMMY_POSTCODES = {"00000", "000000", "12345", "123456"}
LANDMARK_TERMS = ("opposite", "near", "behind", "beside", "blue gate", "yellow filling station")


def _ascii(value):
    value = unicodedata.normalize("NFKD", value or "")
    return "".join(ch for ch in value if not unicodedata.combining(ch)).encode("ascii", "ignore").decode("ascii")


def sanitise_carrier_lines(lines, max_length=35, encoding="ascii"):
    """Return safe candidates and explicit overflow; never silently discard clipped content."""
    output, overflow = [], []
    for source in lines:
        normalised = re.sub(r"\s+", " ", (source or "").replace("\u2013", "-").replace("\u2014", "-")).strip()
        if encoding == "ascii":
            normalised = _ascii(normalised)
        if len(normalised) <= max_length:
            output.append(normalised)
            continue
        cut = normalised.rfind(" ", 0, max_length + 1)
        cut = cut if cut > 0 else max_length
        output.append(normalised[:cut].rstrip())
        overflow.append(normalised[cut:].strip())
    return {"lines": output, "overflow": overflow, "requires_review": bool(overflow)}


def assess_address(address, phone, carrier_code=None, service_code=None, policy=None):
    """Deterministic baseline only. No geocoding, postcode lookup or carrier API is implied."""
    text = " ".join(str(address.get(k) or "") for k in ("street", "street2", "city", "zip", "country")).strip()
    reasons = []
    status = "green"
    postcode = str(address.get("zip") or "").strip().upper().replace(" ", "")
    phone_required = policy.phone_required if policy else True

    if phone_required and (not phone or len(re.sub(r"\D", "", phone)) < 7):
        status = "red"
        reasons.append("PHONE_MISSING_OR_INVALID")
    po_box = bool(re.search(r"\b(P\.?O\.?\s*BOX|POST OFFICE BOX)\b", text, re.I))
    if po_box and policy and not policy.po_box_allowed:
        status = "red"
        reasons.append("PO_BOX_NOT_ACCEPTED_BY_CARRIER")
    if not any(address.get(key) for key in ("street", "street2", "city", "zip")):
        status = "red"
        reasons.append("ADDRESS_MISSING")
    if postcode in DUMMY_POSTCODES:
        if status != "red":
            status = "amber"
        reasons.append("DUMMY_POSTCODE")
    elif not postcode:
        if status != "red":
            status = "amber"
        reasons.append("POSTCODE_MISSING")
    if any(term in text.lower() for term in LANDMARK_TERMS):
        if status != "red":
            status = "amber"
        reasons.append("LANDMARK_BASED_ADDRESS")

    max_length = policy.max_line_length if policy else 35
    encoding = policy.encoding if policy else "ascii"
    line_result = sanitise_carrier_lines(
        [address.get("street") or "", address.get("street2") or "", address.get("city") or ""],
        max_length=max_length, encoding=encoding,
    )
    if line_result["requires_review"]:
        if status == "green":
            status = "amber"
        reasons.append("CARRIER_LINE_OVERFLOW")

    return {
        "status": status,
        "confidence": 0.55 if status == "green" else 0.8,
        "reason_codes": reasons,
        "carrier_safe_lines": line_result["lines"],
        "carrier_overflow": line_result["overflow"],
        "digital_postcode": None,
        "policy_version": "deterministic-baseline-v1",
        "requires_human_review": line_result["requires_review"] or status != "green",
    }
