import json
import time

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ConfigDict

from .engine import assess
from .security import sign_response, verify_request


app = FastAPI(title="Forwarder Risk Firewall", version="0.1.0", docs_url=None, redoc_url=None)


class Address(BaseModel):
    model_config = ConfigDict(extra="forbid")
    street: str = ""
    street2: str = ""
    city: str = ""
    postcode: str = ""
    country: str = ""


class CarrierPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")
    max_line_length: int = Field(ge=1, le=255)
    encoding: str = Field(pattern="^(ascii|utf8)$")
    po_box_allowed: bool = False
    phone_required: bool = True


class AssessmentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tenant_id: int = Field(gt=0)
    request_id: str = Field(min_length=1, max_length=128)
    policy_version: str = Field(min_length=1, max_length=64)
    address: Address
    phone: str = ""
    carrier_code: str = Field(min_length=1, max_length=64)
    service_code: str = Field(min_length=1, max_length=64)
    policy: CarrierPolicy


@app.get("/healthz")
async def health():
    return {"status": "ok", "engine": "deterministic-baseline-v1"}


@app.post("/v1/assess")
async def evaluate(request: Request, x_forwarder_timestamp: str = Header(default=""),
                   x_forwarder_signature: str = Header(default="")):
    raw = await request.body()
    try:
        parsed = AssessmentRequest.model_validate_json(raw)
    except Exception:
        raise HTTPException(status_code=422, detail="Invalid assessment payload")
    if not verify_request(x_forwarder_timestamp, x_forwarder_signature, raw, parsed.tenant_id):
        raise HTTPException(status_code=401, detail="Invalid request signature")
    result = assess(parsed.model_dump())
    body = json.dumps(result, separators=(",", ":"), ensure_ascii=False).encode()
    timestamp = str(int(time.time()))
    return JSONResponse(
        content=result,
        headers={
            "X-Forwarder-Timestamp": timestamp,
            "X-Forwarder-Signature": sign_response(timestamp, body, parsed.tenant_id),
            "Cache-Control": "no-store",
        },
    )
