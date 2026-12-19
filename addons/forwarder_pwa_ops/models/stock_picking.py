import hashlib
import json
import uuid

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


RISK_STATES = [
    ("unscored", "Unscored"),
    ("queued", "Queued"),
    ("green", "GREEN - Cleared"),
    ("amber", "AMBER - Recipient verification required"),
    ("red", "RED - Dispatch blocked"),
]


class StockPicking(models.Model):
    _inherit = "stock.picking"

    forwarder_rider_id = fields.Many2one(
        "res.users", string="Assigned Rider", copy=False, index=True, tracking=True,
        domain=lambda self: [("all_group_ids", "in", self.env.ref("forwarder_pwa_ops.group_forwarder_rider").id)],
    )
    forwarder_carrier_code = fields.Char(copy=False, index=True, tracking=True)
    forwarder_service_code = fields.Char(copy=False, index=True, tracking=True)
    forwarder_risk_status = fields.Selection(
        RISK_STATES, default="unscored", copy=False, index=True, tracking=True,
        string="Address risk",
    )
    forwarder_risk_reason_codes = fields.Char(copy=False, readonly=True, tracking=True)
    forwarder_risk_assessed_at = fields.Datetime(copy=False, readonly=True)
    forwarder_risk_policy_version = fields.Char(copy=False, readonly=True)
    forwarder_risk_address_fingerprint = fields.Char(copy=False, readonly=True)
    forwarder_risk_assessment_ids = fields.One2many("forwarder.risk.assessment", "picking_id")
    forwarder_risk_override_reason = fields.Text(copy=False, readonly=True, tracking=True)
    forwarder_risk_override_by = fields.Many2one("res.users", copy=False, readonly=True, tracking=True)
    forwarder_risk_override_at = fields.Datetime(copy=False, readonly=True, tracking=True)
    forwarder_risk_override_address_fingerprint = fields.Char(copy=False, readonly=True)
    forwarder_risk_override_policy_version = fields.Char(copy=False, readonly=True)

    @api.constrains("forwarder_rider_id", "company_id")
    def _check_forwarder_rider_assignment(self):
        for picking in self:
            rider = picking.forwarder_rider_id
            rider_group = self.env.ref("forwarder_pwa_ops.group_forwarder_rider")
            if rider and (
                rider_group not in rider.all_group_ids
                or picking.company_id not in rider.company_ids
            ):
                raise ValidationError(_("Assigned rider must have the Rider role and access to this company."))

    _RISK_PROTECTED_FIELDS = {
        "forwarder_risk_status", "forwarder_risk_reason_codes",
        "forwarder_risk_assessed_at", "forwarder_risk_policy_version",
        "forwarder_risk_address_fingerprint", "forwarder_risk_override_reason",
        "forwarder_risk_override_by", "forwarder_risk_override_at",
        "forwarder_risk_override_address_fingerprint", "forwarder_risk_override_policy_version",
    }

    def _forwarder_current_address_fingerprint(self):
        self.ensure_one()
        partner = self.partner_id
        payload = {
            "name": partner.name or "", "street": partner.street or "",
            "street2": partner.street2 or "", "city": partner.city or "",
            "zip": partner.zip or "", "state": partner.state_id.code or "",
            "country": partner.country_id.code or "",
            "phone": partner.phone or "",
            "mobile": partner.mobile or "",
            "company_id": self.company_id.id,
            "carrier_code": self.forwarder_carrier_code or "",
            "service_code": self.forwarder_service_code or "",
            "policy_version": self.company_id.forwarder_risk_policy_version or "v1",
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def write(self, vals):
        protected = self._RISK_PROTECTED_FIELDS.intersection(vals)
        if protected and not self.env.su:
            raise AccessError(_("Risk decisions and override audit fields can only be written by trusted server-side workflows."))
        result = super().write(vals)
        if "partner_id" in vals:
            self.sudo().write({
                "forwarder_risk_status": "unscored",
                "forwarder_risk_reason_codes": False,
                "forwarder_risk_assessed_at": False,
                "forwarder_risk_policy_version": False,
                "forwarder_risk_address_fingerprint": False,
                "forwarder_risk_override_reason": False,
                "forwarder_risk_override_by": False,
                "forwarder_risk_override_at": False,
                "forwarder_risk_override_address_fingerprint": False,
                "forwarder_risk_override_policy_version": False,
            })
        return result

    def _forwarder_sync_latest_assessment(self, assessment):
        self.ensure_one()
        if assessment.picking_id != self or assessment.company_id != self.company_id:
            raise ValidationError(_("Assessment does not belong to this transfer and company."))
        self.sudo().write({
            "forwarder_risk_status": assessment.status if assessment.status in ("green", "amber", "red") else "queued",
            "forwarder_risk_reason_codes": ",".join(assessment.reason_codes or []),
            "forwarder_risk_assessed_at": assessment.assessed_at,
            "forwarder_risk_policy_version": assessment.policy_version,
            "forwarder_risk_address_fingerprint": assessment.address_fingerprint,
            "forwarder_risk_override_reason": False,
            "forwarder_risk_override_by": False,
            "forwarder_risk_override_at": False,
            "forwarder_risk_override_address_fingerprint": False,
            "forwarder_risk_override_policy_version": False,
        })

    def action_forwarder_request_risk_assessment(self, idempotency_key=None):
        for picking in self:
            if picking.picking_type_code != "outgoing":
                continue
            fingerprint = picking._forwarder_current_address_fingerprint()
            key = idempotency_key or str(uuid.uuid4())
            Assessment = self.env["forwarder.risk.assessment"].sudo()
            existing = Assessment.search([
                ("company_id", "=", picking.company_id.id),
                ("idempotency_key", "=", key),
            ], limit=1)
            if existing:
                if existing.picking_id != picking or existing.address_fingerprint != fingerprint:
                    raise ValidationError(_("Idempotency key was already used for a different parcel or address."))
                continue
            assessment = Assessment.create({
                "name": picking.name,
                "company_id": picking.company_id.id,
                "picking_id": picking.id,
                "address_fingerprint": fingerprint,
                "policy_version": picking.company_id.forwarder_risk_policy_version or "v1",
                "idempotency_key": key,
                "status": "queued",
            })
            picking._forwarder_sync_latest_assessment(assessment)
            picking.message_post(body=_("Pre-dispatch address assessment queued. Provider dispatch is not configured until a risk adapter is installed."))
        return True

    def action_assign(self):
        result = super().action_assign()
        for picking in self.filtered(
            lambda p: p.picking_type_code == "outgoing"
            and p.company_id.forwarder_risk_gate_enabled
            and p.state not in ("done", "cancel")
            and (
                p.forwarder_risk_status == "unscored"
                or p.forwarder_risk_address_fingerprint != p._forwarder_current_address_fingerprint()
                or p.forwarder_risk_policy_version != (p.company_id.forwarder_risk_policy_version or "v1")
            )
        ):
            picking.action_forwarder_request_risk_assessment()
        return result

    def action_forwarder_request_whatsapp_verification(self):
        self.ensure_one()
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse permission is required."))
        self.env["forwarder.mobile.api"].start_recipient_verification(self.id)
        return True

    def action_forwarder_authorise_dispatch_override(self):
        self.ensure_one()
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_risk_manager"):
            raise AccessError(_("Only an authorised risk manager may approve a dispatch override."))
        return {
            "type": "ir.actions.act_window",
            "name": _("Approve Dispatch Override"),
            "res_model": "forwarder.risk.override.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {"default_picking_id": self.id},
        }

    def _forwarder_check_dispatch_gate(self):
        blocked = self.filtered(
            lambda p: p.picking_type_code == "outgoing"
            and p.company_id.forwarder_risk_gate_enabled
            and (
                p.forwarder_risk_status != "green"
                or p.forwarder_risk_address_fingerprint != p._forwarder_current_address_fingerprint()
                or p.forwarder_risk_policy_version != (p.company_id.forwarder_risk_policy_version or "v1")
                or not p.forwarder_risk_assessed_at
            )
            and not (
                p.forwarder_risk_override_reason
                and p.forwarder_risk_override_by
                and p.forwarder_risk_override_at
                and p.forwarder_risk_override_address_fingerprint == p._forwarder_current_address_fingerprint()
                and p.forwarder_risk_override_policy_version == (p.company_id.forwarder_risk_policy_version or "v1")
            )
        )
        if blocked:
            raise UserError(_(
                "Dispatch blocked by the Address Risk Firewall for: %s. "
                "A current GREEN assessment or a fully audited authorised override is required."
            ) % ", ".join(blocked.mapped("name")))
        return True

    def button_validate(self):
        self._forwarder_check_dispatch_gate()
        return super().button_validate()

    def _action_done(self):
        self._forwarder_check_dispatch_gate()
        return super()._action_done()
