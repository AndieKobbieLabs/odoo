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
        if not isinstance(payload, dict) or not required.issubset(payload):
            return request.make_json_response({"accepted": False}, status=401)
        if (not isinstance(payload.get("event_id"), str) or not payload["event_id"] or len(payload["event_id"]) > 128
                or not isinstance(payload.get("company_id"), int) or isinstance(payload.get("company_id"), bool) or payload["company_id"] <= 0
                or not isinstance(payload.get("assessment_id"), int) or isinstance(payload.get("assessment_id"), bool) or payload["assessment_id"] <= 0
                or not isinstance(payload.get("status"), str)
                or not isinstance(payload.get("policy_version"), str)):
            return request.make_json_response({"accepted": False}, status=400)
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
        if assessment.status not in ("queued", "error"):
            event.write({"state": "rejected"})
            return request.make_json_response({"accepted": False, "reason": "assessment_not_pending"}, status=409)
        assessment.apply_verdict(payload)
        event.write({"state": "processed", "processed_at": fields.Datetime.now()})
        return request.make_json_response({"accepted": True})

    @http.route("/forwarder/v1/recipient/confirmation", type="http", auth="public",
                methods=["POST"], csrf=False, save_session=False)
    def recipient_confirmation(self, **kwargs):
        payload = self._verified_payload()
        required = {"event_id", "company_id", "verification_id", "challenge_ref",
                    "latitude", "longitude"}
        if not payload or not required.issubset(payload):
            return request.make_json_response({"accepted": False}, status=401)
        if (not isinstance(payload.get("event_id"), str) or not payload["event_id"] or len(payload["event_id"]) > 128
                or not isinstance(payload.get("company_id"), int) or isinstance(payload.get("company_id"), bool) or payload["company_id"] <= 0
                or not isinstance(payload.get("verification_id"), int) or isinstance(payload.get("verification_id"), bool) or payload["verification_id"] <= 0
                or not isinstance(payload.get("challenge_ref"), str) or not 1 <= len(payload["challenge_ref"]) <= 128
                or isinstance(payload.get("latitude"), bool) or isinstance(payload.get("longitude"), bool)):
            return request.make_json_response({"accepted": False}, status=400)
        company = request.env["res.company"].sudo().browse(payload["company_id"]).exists()
        if not company:
            return request.make_json_response({"accepted": False}, status=404)
        Event = request.env["forwarder.webhook.event"].sudo()
        if Event.search_count([("company_id", "=", company.id), ("event_id", "=", str(payload["event_id"]))]):
            return request.make_json_response({"accepted": True, "duplicate": True})
        verification = request.env["forwarder.recipient.verification"].sudo().search([
            ("id", "=", payload["verification_id"]),
            ("company_id", "=", company.id),
            ("challenge_ref", "=", payload["challenge_ref"]),
            ("status", "in", ["queued", "sent"]),
        ], limit=1)
        if not verification or (verification.expires_at and verification.expires_at < fields.Datetime.now()):
            return request.make_json_response({"accepted": False}, status=404)
        try:
            lat, lon = float(payload["latitude"]), float(payload["longitude"])
        except (TypeError, ValueError):
            return request.make_json_response({"accepted": False}, status=400)
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return request.make_json_response({"accepted": False}, status=400)
        Event.create({
            "event_id": str(payload["event_id"]), "company_id": company.id,
            "event_type": "recipient.confirmation",
            "payload_hash": hashlib.sha256(request.httprequest.get_data(cache=True)).hexdigest(),
            "state": "processed", "processed_at": fields.Datetime.now(),
        })
        verification.write({
            "status": "confirmed", "confirmed_at": fields.Datetime.now(),
            "confirmed_latitude": lat, "confirmed_longitude": lon,
            "confirmed_gate": payload.get("gate"),
            "confirmed_floor": payload.get("floor"),
            "confirmed_unit": payload.get("unit"),
            "confirmed_care_of": payload.get("care_of"),
        })
        partner = verification.picking_id.partner_id
        partner.sudo().write({
            "forwarder_door_latitude": lat,
            "forwarder_door_longitude": lon,
            "forwarder_door_gate": payload.get("gate"),
            "forwarder_door_floor": payload.get("floor"),
            "forwarder_door_unit": payload.get("unit"),
            "forwarder_door_care_of": payload.get("care_of"),
            "forwarder_door_verified_at": fields.Datetime.now(),
            "forwarder_door_verification_source": "whatsapp",
        })
        verification.picking_id.message_post(body="Recipient confirmed delivery-door details through WhatsApp Flow.")
        return request.make_json_response({"accepted": True})
