import hashlib
import hmac
import json
import os
import time


def secret_for_tenant(tenant_id):
    mapping = json.loads(os.environ.get("RISK_FIREWALL_HMAC_SECRETS", "{}"))
    return mapping.get(str(tenant_id)) or os.environ.get("RISK_FIREWALL_HMAC_SECRET", "")


def verify_request(timestamp: str, signature: str, raw_body: bytes, tenant_id: int) -> bool:
    secret = secret_for_tenant(tenant_id)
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


def sign_response(timestamp: str, raw_body: bytes, tenant_id: int) -> str:
    secret = secret_for_tenant(tenant_id)
    digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw_body, hashlib.sha256).hexdigest()
    return "sha256=" + digest
