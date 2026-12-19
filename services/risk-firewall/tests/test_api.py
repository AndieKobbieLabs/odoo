import hashlib
import hmac
import json
import time

from fastapi.testclient import TestClient

from app.main import app


def payload():
    return {
        "tenant_id": 7,
        "request_id": "synthetic-request-01",
        "policy_version": "test-policy-v1",
        "address": {
            "street": "10 Example Road",
            "street2": "",
            "city": "Lagos",
            "postcode": "100001",
            "country": "Nigeria",
        },
        "phone": "+2348012345678",
        "carrier_code": "TEST",
        "service_code": "STANDARD",
        "policy": {
            "max_line_length": 35,
            "encoding": "ascii",
            "po_box_allowed": False,
            "phone_required": True,
        },
    }


def signed_headers(raw, secret="tenant-secret"):
    timestamp = str(int(time.time()))
    digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
    return {
        "X-Forwarder-Timestamp": timestamp,
        "X-Forwarder-Signature": "sha256=" + digest,
        "Content-Type": "application/json",
    }


def test_assessment_requires_valid_tenant_signature(monkeypatch):
    monkeypatch.setenv("RISK_FIREWALL_HMAC_SECRETS", json.dumps({"7": "tenant-secret"}))
    raw = json.dumps(payload(), separators=(",", ":")).encode()
    response = TestClient(app).post("/v1/assess", content=raw, headers=signed_headers(raw))
    assert response.status_code == 200
    assert response.json()["request_id"] == "synthetic-request-01"
    timestamp = response.headers["X-Forwarder-Timestamp"]
    expected = hmac.new(
        b"tenant-secret", timestamp.encode() + b"." + response.content, hashlib.sha256
    ).hexdigest()
    assert response.headers["X-Forwarder-Signature"] == "sha256=" + expected


def test_assessment_rejects_invalid_signature(monkeypatch):
    monkeypatch.setenv("RISK_FIREWALL_HMAC_SECRETS", json.dumps({"7": "tenant-secret"}))
    raw = json.dumps(payload(), separators=(",", ":")).encode()
    headers = signed_headers(raw)
    headers["X-Forwarder-Signature"] = "sha256=invalid"
    response = TestClient(app).post("/v1/assess", content=raw, headers=headers)
    assert response.status_code == 401
