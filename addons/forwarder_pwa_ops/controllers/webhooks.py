import hashlib
import hmac
import json
import time

from odoo import fields, http
from odoo.http import request


class ForwarderWebhookController(http.Controller):

    def _verified_payload(self):
        raw = request.httprequest.get_data(cache=True)
        timestamp = request.httprequest.headers.get("X-Forwarder-Timestamp", "")
        signature = request.httprequest.headers.get("X-Forwarder-Signature", "")
        try:
            stamp = int(timestamp)
        except (TypeError, ValueError):
            return None
        if abs(int(time.time()) - stamp) > 300:
            return None
        secret = request.env["ir.config_parameter"].sudo().get_param("forwarder.webhook_hmac_secret")
        if not secret:
            return None
        digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, "sha256=" + digest):
            return None
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    @http.route("/forwarder/v1/risk/callback", type="http", auth="public",
                methods=["POST"], csrf=False, save_session=False)
    def risk_callback(self, **kwargs):
        payload = self._verified_payload()
        required = {"event_id", "company_id", "assessment_id", "status"}
        if not payload or not required.issubset(payload):
            return request.make_json_response({"accepted": False}, status=401)
        company = request.env["res.company"].sudo().browse(payload["company_id"]).exists()
        if not company:
            return request.make_json_response({"accepted": False}, status=404)
        Event = request.env["forwarder.webhook.event"].sudo()
        existing = Event.search([("company_id", "=", company.id), ("event_id", "=", payload["event_id"])], limit=1)
        if existing:
            return request.make_json_response({"accepted": True, "duplicate": True})
        event = Event.create({
            "event_id": str(payload["event_id"]),
            "company_id": company.id,
            "event_type": "risk.verdict",
            "payload_hash": hashlib.sha256(request.httprequest.get_data(cache=True)).hexdigest(),
        })
        assessment = request.env["forwarder.risk.assessment"].sudo().search([
            ("id", "=", payload["assessment_id"]),
            ("company_id", "=", company.id),
        ], limit=1)
        if not assessment:
            event.write({"state": "rejected"})
            return request.make_json_response({"accepted": False}, status=404)
        assessment.apply_verdict(payload)
        event.write({"state": "processed", "processed_at": fields.Datetime.now()})
        return request.make_json_response({"accepted": True})
