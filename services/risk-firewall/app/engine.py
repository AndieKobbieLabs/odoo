import re
import unicodedata


DUMMY_POSTCODES = {"00000", "000000", "12345", "123456"}
LANDMARK_TERMS = ("opposite", "near", "behind", "beside", "blue gate", "yellow filling station")


def ascii_text(value: str) -> str:
    normal = unicodedata.normalize("NFKD", value or "")
    return "".join(ch for ch in normal if not unicodedata.combining(ch)).encode("ascii", "ignore").decode("ascii")


def carrier_lines(lines: list[str], max_length: int, encoding: str) -> dict:
    safe, overflow = [], []
    for value in lines:
        line = re.sub(r"\s+", " ", (value or "").replace("\u2013", "-").replace("\u2014", "-")).strip()
        if encoding == "ascii":
            line = ascii_text(line)
        if len(line) <= max_length:
            safe.append(line)
        else:
            split_at = line.rfind(" ", 0, max_length + 1)
            split_at = split_at if split_at > 0 else max_length
            safe.append(line[:split_at].rstrip())
            overflow.append(line[split_at:].strip())
    return {"lines": safe, "overflow": overflow, "requires_review": bool(overflow)}


def assess(payload: dict) -> dict:
    address = payload["address"]
    policy = payload["policy"]
    full_text = " ".join(str(address.get(key) or "") for key in ("street", "street2", "city", "postcode", "country"))
    postcode = re.sub(r"\s+", "", str(address.get("postcode") or "")).upper()
    reasons = []
    status = "green"

    digits = re.sub(r"\D", "", payload.get("phone") or "")
    if policy.get("phone_required", True) and len(digits) < 7:
        status = "red"
        reasons.append("PHONE_MISSING_OR_INVALID")
    if re.search(r"\b(P\.?O\.?\s*BOX|POST OFFICE BOX)\b", full_text, re.I) and not policy.get("po_box_allowed", False):
        status = "red"
        reasons.append("PO_BOX_NOT_ACCEPTED_BY_CARRIER")
    if not any(address.get(key) for key in ("street", "street2", "city", "postcode")):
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
    if any(term in full_text.lower() for term in LANDMARK_TERMS):
        if status != "red":
            status = "amber"
        reasons.append("LANDMARK_BASED_ADDRESS")

    formatted = carrier_lines(
        [address.get("street", ""), address.get("street2", ""), address.get("city", "")],
        max_length=policy["max_line_length"],
        encoding=policy["encoding"],
    )
    if formatted["requires_review"]:
        if status == "green":
            status = "amber"
        reasons.append("CARRIER_LINE_OVERFLOW")

    return {
        "request_id": payload["request_id"],
        "status": status,
        "confidence": 0.55 if status == "green" else 0.8,
        "reason_codes": reasons,
        "carrier_safe_lines": formatted["lines"],
        "carrier_overflow": formatted["overflow"],
        "requires_human_review": status != "green" or formatted["requires_review"],
        "policy_version": payload["policy_version"],
        "provider_reference": "deterministic-baseline-v1",
        "digital_postcode": None,
    }
