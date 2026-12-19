import hashlib
import json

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
    digital_postcode = fields.Char(readonly=True)
    provider_reference = fields.Char(readonly=True, index=True)
    assessed_at = fields.Datetime(readonly=True)
    idempotency_key = fields.Char(required=True, index=True, copy=False)
    stale = fields.Boolean(compute="_compute_stale", store=True, index=True)

    _idempotency_unique = models.Constraint(
        "unique(company_id, idempotency_key)",
        "An assessment request with this idempotency key already exists.",
    )

    @api.depends("address_fingerprint", "picking_id.partner_id", "picking_id.partner_id.street",
                 "picking_id.partner_id.street2", "picking_id.partner_id.city",
                 "picking_id.partner_id.zip", "picking_id.partner_id.country_id",
                 "company_id.forwarder_risk_policy_version")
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
        if self.stale:
            raise ValidationError(_("Cannot apply a verdict to an assessment for an outdated address."))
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
        self.write({
            "status": status,
            "confidence": confidence,
            "reason_codes": reason_codes,
            "carrier_safe_lines": lines,
            "digital_postcode": verdict.get("digital_postcode"),
            "provider_reference": verdict.get("provider_reference"),
            "assessed_at": fields.Datetime.now(),
        })
        self.picking_id._forwarder_sync_latest_assessment(self)
        return True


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
