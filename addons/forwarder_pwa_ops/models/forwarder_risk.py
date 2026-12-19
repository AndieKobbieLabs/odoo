import hashlib
import hmac
import json
import time
import uuid
from datetime import timedelta

import requests

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class ForwarderRiskAssessment(models.Model):
    _name = "forwarder.risk.assessment"
    _description = "Forwarder Address Risk Assessment"
    _order = "create_date desc"
    _inherit = ["mail.thread"]

    name = fields.Char(required=True, default=lambda self: _("New"), copy=False, index=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    picking_id = fields.Many2one("stock.picking", required=True, ondelete="cascade", index=True)
    partner_id = fields.Many2one(related="picking_id.partner_id", store=True, index=True)
    address_fingerprint = fields.Char(required=True, index=True, readonly=True)
    policy_version = fields.Char(required=True, readonly=True)
    status = fields.Selection([
        ("queued", "Queued"), ("green", "GREEN"), ("amber", "AMBER"), ("red", "RED"),
        ("error", "Provider Error"),
    ], required=True, default="queued", index=True, tracking=True)
    confidence = fields.Float(digits=(3, 2), readonly=True)
    reason_codes = fields.Json(readonly=True)
    carrier_safe_lines = fields.Json(readonly=True)
    carrier_overflow = fields.Json(readonly=True)
    digital_postcode = fields.Char(readonly=True)
    provider_reference = fields.Char(readonly=True, index=True)
    assessed_at = fields.Datetime(readonly=True)
    idempotency_key = fields.Char(required=True, index=True, copy=False)
    stale = fields.Boolean(compute="_compute_stale", store=True, index=True)
    attempt_count = fields.Integer(default=0, readonly=True)
    next_attempt_at = fields.Datetime(readonly=True, index=True)
    provider_error = fields.Text(readonly=True)

    _idempotency_unique = models.Constraint(
        "unique(company_id, idempotency_key)",
        "An assessment request with this idempotency key already exists.",
    )

    @api.depends("address_fingerprint", "picking_id.partner_id", "picking_id.partner_id.name",
                 "picking_id.partner_id.street", "picking_id.partner_id.street2",
                 "picking_id.partner_id.city", "picking_id.partner_id.zip",
                 "picking_id.partner_id.state_id", "picking_id.partner_id.state_id.code",
                 "picking_id.partner_id.country_id", "picking_id.partner_id.country_id.code",
                 "picking_id.partner_id.phone", "picking_id.partner_id.mobile",
                 "picking_id.company_id", "company_id.forwarder_risk_policy_version",
                 "picking_id.forwarder_carrier_code", "picking_id.forwarder_service_code")
    def _compute_stale(self):
        for record in self:
            record.stale = (
                record.address_fingerprint != record.picking_id._forwarder_current_address_fingerprint()
                or record.policy_version != (record.company_id.forwarder_risk_policy_version or "v1")
            )

    @api.model
    def fingerprint_address(self, partner):
        values = {
            "name": partner.name or "", "street": partner.street or "",
            "street2": partner.street2 or "", "city": partner.city or "",
            "zip": partner.zip or "", "state": partner.state_id.code or "",
            "country": partner.country_id.code or "",
        }
        raw = json.dumps(values, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(raw.encode()).hexdigest()

    def apply_verdict(self, verdict):
        self.ensure_one()
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_risk_manager") and not self.env.su:
            raise UserError(_("Only the trusted integration or a risk manager can apply a verdict."))
        if self.status not in ("queued", "error"):
            raise ValidationError(_("Only a pending assessment can accept a verdict."))
        if self.stale:
            raise ValidationError(_("Cannot apply a verdict to an assessment for an outdated address."))
        if verdict.get("policy_version") != self.policy_version:
            raise ValidationError(_("Risk provider returned a verdict for a different policy version."))
        status = verdict.get("status")
        if status not in ("green", "amber", "red"):
            raise ValidationError(_("Unsupported risk verdict."))
        confidence = verdict.get("confidence", 0.0)
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValidationError(_("Confidence must be between 0 and 1."))
        reason_codes = verdict.get("reason_codes") or []
        if not isinstance(reason_codes, list) or any(not isinstance(code, str) for code in reason_codes):
            raise ValidationError(_("Risk reason codes must be a list of strings."))
        lines = verdict.get("carrier_safe_lines") or []
        if not isinstance(lines, list) or any(not isinstance(line, str) for line in lines):
            raise ValidationError(_("Carrier-safe lines must be a list of strings."))
        picking = self.picking_id
        policy = self.env["forwarder.carrier.policy"].sudo().search([
            ("company_id", "=", self.company_id.id),
            ("carrier_code", "=", picking.forwarder_carrier_code or ""),
            ("service_code", "in", [picking.forwarder_service_code or "*", "*"]),
            ("active", "=", True),
        ], order="service_code desc", limit=1)
        if not policy:
            raise ValidationError(_("Carrier policy disappeared before the verdict was applied."))
        overflow = verdict.get("carrier_overflow") or []
        if not isinstance(overflow, list) or any(not isinstance(line, str) for line in overflow):
            raise ValidationError(_("Carrier overflow must be a list of strings."))
        if verdict.get("requires_human_review") and status == "green":
            status = "amber"
        if overflow and status == "green":
            status = "amber"
        if any(len(line) > policy.max_line_length for line in lines):
            raise ValidationError(_("Risk provider returned a carrier line longer than the configured limit."))
        if policy.encoding == "ascii" and any(not line.isascii() for line in lines):
            raise ValidationError(_("Risk provider returned non-ASCII content for an ASCII carrier policy."))
        self.write({
            "status": status,
            "confidence": confidence,
            "reason_codes": reason_codes,
            "carrier_safe_lines": lines,
            "carrier_overflow": overflow,
            "digital_postcode": verdict.get("digital_postcode"),
            "provider_reference": verdict.get("provider_reference"),
            "assessed_at": fields.Datetime.now(),
            "provider_error": False,
            "next_attempt_at": False,
        })
        self.picking_id._forwarder_sync_latest_assessment(self)
        return True

    @api.model
    def _cron_process_queue(self, limit=25):
        now = fields.Datetime.now()
        assessments = self.sudo().search([
            ("status", "in", ["queued", "error"]),
            ("attempt_count", "<", 5),
            "|", ("next_attempt_at", "=", False), ("next_attempt_at", "<=", now),
        ], limit=limit, order="create_date, id")
        for assessment in assessments:
            company = assessment.company_id
            picking = assessment.picking_id
            try:
                endpoint = (company.forwarder_risk_service_url or "").strip().rstrip("/")
                secret = company.forwarder_risk_service_secret or ""
                if not endpoint.startswith("https://") or not secret:
                    raise ValueError("Risk Firewall HTTPS URL and tenant HMAC secret must be configured.")
                policy = self.env["forwarder.carrier.policy"].sudo().search([
                    ("company_id", "=", company.id),
                    ("carrier_code", "=", picking.forwarder_carrier_code or ""),
                    ("service_code", "in", [picking.forwarder_service_code or "*", "*"]),
                    ("active", "=", True),
                ], order="service_code desc", limit=1)
                if not policy:
                    raise ValueError("No active carrier policy matches this transfer.")
                payload = {
                    "tenant_id": company.id,
                    "request_id": assessment.idempotency_key,
                    "policy_version": assessment.policy_version,
                    "address": {
                        "street": picking.partner_id.street or "",
                        "street2": picking.partner_id.street2 or "",
                        "city": picking.partner_id.city or "",
                        "postcode": picking.partner_id.zip or "",
                        "country": picking.partner_id.country_id.name or "",
                    },
                    "phone": picking.partner_id.mobile or picking.partner_id.phone or "",
                    "carrier_code": policy.carrier_code,
                    "service_code": picking.forwarder_service_code or policy.service_code,
                    "policy": {
                        "max_line_length": policy.max_line_length,
                        "encoding": policy.encoding,
                        "po_box_allowed": policy.po_box_allowed,
                        "phone_required": policy.phone_required,
                    },
                }
                raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
                timestamp = str(int(time.time()))
                digest = hmac.new(secret.encode(), timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
                response = requests.post(
                    endpoint + "/v1/assess",
                    data=raw,
                    headers={
                        "Content-Type": "application/json",
                        "X-Forwarder-Timestamp": timestamp,
                        "X-Forwarder-Signature": "sha256=" + digest,
                    },
                    timeout=(3, 10),
                    allow_redirects=False,
                )
                response.raise_for_status()
                response_timestamp = response.headers.get("X-Forwarder-Timestamp", "")
                response_signature = response.headers.get("X-Forwarder-Signature", "")
                try:
                    response_stamp = int(response_timestamp)
                except (TypeError, ValueError):
                    raise ValueError("Risk provider response timestamp is missing or invalid.")
                if abs(int(time.time()) - response_stamp) > 300:
                    raise ValueError("Risk provider response timestamp is outside the allowed window.")
                expected = hmac.new(
                    secret.encode(), response_timestamp.encode() + b"." + response.content, hashlib.sha256
                ).hexdigest()
                if not hmac.compare_digest(response_signature, "sha256=" + expected):
                    raise ValueError("Risk provider response signature is invalid.")
                verdict = response.json()
                if verdict.get("request_id") != assessment.idempotency_key:
                    raise ValueError("Risk provider response does not match the assessment request.")
                assessment.apply_verdict(verdict)
            except Exception as error:
                attempt = assessment.attempt_count + 1
                assessment.write({
                    "status": "error",
                    "attempt_count": attempt,
                    "provider_error": str(error)[:500],
                    "next_attempt_at": fields.Datetime.now() + timedelta(minutes=min(2 ** attempt, 60)),
                })
        return len(assessments)



class ForwarderCarrierPolicy(models.Model):
    _name = "forwarder.carrier.policy"
    _description = "Forwarder Carrier Address Policy"
    _order = "company_id, carrier_code, service_code"

    name = fields.Char(required=True)
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    carrier_code = fields.Char(required=True, index=True)
    service_code = fields.Char(required=True, default="*")
    max_line_length = fields.Integer(required=True, default=35)
    encoding = fields.Selection([("ascii", "ASCII"), ("utf8", "UTF-8")], default="ascii", required=True)
    po_box_allowed = fields.Boolean(default=False)
    phone_required = fields.Boolean(default=True)
    active = fields.Boolean(default=True)

    _carrier_service_unique = models.Constraint(
        "unique(company_id, carrier_code, service_code)",
        "A policy already exists for this carrier and service.",
    )

    @api.constrains("max_line_length")
    def _check_max_line_length(self):
        for record in self:
            if not 1 <= record.max_line_length <= 255:
                raise ValidationError(_("Maximum line length must be between 1 and 255."))

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records._bump_company_policy_version()
        return records

    def write(self, vals):
        companies = self.mapped("company_id")
        result = super().write(vals)
        companies |= self.mapped("company_id")
        companies._bump_forwarder_risk_policy_version()
        return result

    def unlink(self):
        companies = self.mapped("company_id")
        result = super().unlink()
        companies._bump_forwarder_risk_policy_version()
        return result

    def _bump_company_policy_version(self):
        self.mapped("company_id")._bump_forwarder_risk_policy_version()


class ForwarderRecipientVerification(models.Model):
    _name = "forwarder.recipient.verification"
    _description = "Forwarder Recipient Door Verification"
    _order = "create_date desc"

    name = fields.Char(required=True, copy=False, default=lambda self: _("New"))
    company_id = fields.Many2one("res.company", required=True, default=lambda self: self.env.company, index=True)
    picking_id = fields.Many2one("stock.picking", required=True, ondelete="cascade", index=True)
    status = fields.Selection([
        ("draft", "Draft"), ("queued", "Queued for Provider"), ("sent", "Sent"),
        ("confirmed", "Confirmed"), ("expired", "Expired"), ("cancelled", "Cancelled"),
    ], default="draft", required=True, index=True)
    challenge_ref = fields.Char(required=True, index=True, copy=False, groups="base.group_system,forwarder_pwa_ops.group_forwarder_risk_manager")
    recipient_phone = fields.Char(required=True, groups="base.group_system,forwarder_pwa_ops.group_forwarder_risk_manager")
    flow_name = fields.Char(required=True)
    provider_error = fields.Text(readonly=True)

    _challenge_unique = models.Constraint("unique(challenge_ref)", "Verification challenge reference must be unique.")
    provider = fields.Selection([("whatsapp", "WhatsApp")], default="whatsapp", required=True)
    provider_message_id = fields.Char(index=True, copy=False)
    challenge_token_hash = fields.Char(copy=False, groups="base.group_system")
    expires_at = fields.Datetime(index=True)
    confirmed_at = fields.Datetime()
    confirmed_latitude = fields.Float(digits=(9, 6))
    confirmed_longitude = fields.Float(digits=(9, 6))
    confirmed_gate = fields.Char()
    confirmed_floor = fields.Char()
    confirmed_unit = fields.Char()
    confirmed_care_of = fields.Char()
