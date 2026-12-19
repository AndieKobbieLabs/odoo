import hashlib
import hmac
import os
import time


def verify_request(timestamp: str, signature: str, raw_body: bytes) -> bool:
    secret = os.environ.get("RISK_FIREWALL_HMAC_SECRET", "")
    if not secret or not timestamp or not signature:
        return False
    try:
        stamp = int(timestamp)
    except ValueError:
        return False
    if abs(int(time.time()) - stamp) > 300:
        return False
    digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, "sha256=" + digest)


def sign_response(timestamp: str, raw_body: bytes) -> str:
    secret = os.environ.get("RISK_FIREWALL_HMAC_SECRET", "")
    digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw_body, hashlib.sha256).hexdigest()
    return "sha256=" + digest
