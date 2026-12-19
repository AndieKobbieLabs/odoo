from app.engine import assess, carrier_lines


def sample(**overrides):
    payload = {
        "request_id": "synthetic-001",
        "policy_version": "test-v1",
        "address": {
            "street": "10 Example Road", "street2": "", "city": "Lagos",
            "postcode": "100001", "country": "Nigeria",
        },
        "phone": "+2348012345678",
        "carrier_code": "TEST",
        "service_code": "EXPRESS",
        "policy": {
            "max_line_length": 35, "encoding": "ascii",
            "po_box_allowed": False, "phone_required": True,
        },
    }
    payload.update(overrides)
    return payload


def test_clean_synthetic_address_is_green():
    assert assess(sample())["status"] == "green"


def test_dummy_postcode_is_amber():
    payload = sample()
    payload["address"]["postcode"] = "00000"
    assert "DUMMY_POSTCODE" in assess(payload)["reason_codes"]


def test_missing_phone_is_red():
    payload = sample()
    payload["phone"] = ""
    assert assess(payload)["status"] == "red"


def test_line_overflow_is_preserved_for_review():
    result = carrier_lines(["Apartment 12, West Wing, Building 4"], 18, "ascii")
    assert result["requires_review"]
    assert result["overflow"]
    assert len(result["lines"][0]) <= 18


def test_po_box_blocked_when_policy_disallows():
    payload = sample()
    payload["address"]["street"] = "P.O. Box 123"
    assert assess(payload)["status"] == "red"
