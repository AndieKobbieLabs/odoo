import hashlib
import json

from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError


RISK_STATES = [
    ("unscored", "Unscored"),
    ("queued", "Queued"),
    ("green", "GREEN - Cleared"),
    ("amber", "AMBER - Recipient verification required"),
    ("red", "RED - Dispatch blocked"),
]


class StockPicking(models.Model):
    _inherit = "stock.picking"

    forwarder_risk_status = fields.Selection(
        RISK_STATES, default="unscored", copy=False, index=True, tracking=True,
        string="Address risk",
    )
    forwarder_risk_reason_codes = fields.Char(
        copy=False, readonly=True, tracking=True, string="Risk reason codes",
    )
    forwarder_risk_assessed_at = fields.Datetime(
        copy=False, readonly=True, string="Risk assessed at",
    )
    forwarder_risk_policy_version = fields.Char(
        copy=False, readonly=True, string="Risk policy version",
    )
    forwarder_risk_address_fingerprint = fields.Char(
        copy=False, readonly=True, string="Assessed address fingerprint",
    )
    forwarder_risk_override_reason = fields.Text(
        copy=False, readonly=True, tracking=True, string="Dispatch override reason",
    )
    forwarder_risk_override_by = fields.Many2one(
        "res.users", copy=False, readonly=True, tracking=True,
        string="Dispatch override approved by",
    )
    forwarder_risk_override_at = fields.Datetime(
        copy=False, readonly=True, tracking=True,
        string="Dispatch override approved at",
    )

    _RISK_PROTECTED_FIELDS = {
        "forwarder_risk_status",
        "forwarder_risk_reason_codes",
        "forwarder_risk_assessed_at",
        "forwarder_risk_policy_version",
        "forwarder_risk_address_fingerprint",
        "forwarder_risk_override_reason",
        "forwarder_risk_override_by",
        "forwarder_risk_override_at",
    }

    def _forwarder_current_address_fingerprint(self):
        self.ensure_one()
        partner = self.partner_id
        payload = {
            "partner_id": partner.id or False,
            "name": partner.name or "",
            "street": partner.street or "",
            "street2": partner.street2 or "",
            "city": partner.city or "",
            "zip": partner.zip or "",
            "state": partner.state_id.code or "",
            "country": partner.country_id.code or "",
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def write(self, vals):
        protected = self._RISK_PROTECTED_FIELDS.intersection(vals)
        if protected and not self.env.su:
            if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_risk_manager"):
                raise AccessError(_("Only an authorised risk manager or trusted server process may change risk decisions."))
        result = super().write(vals)
        if {"partner_id"} & set(vals):
            # A changed delivery partner invalidates the previous decision and any override.
            super(StockPicking, self).write({
                "forwarder_risk_status": "unscored",
                "forwarder_risk_reason_codes": False,
                "forwarder_risk_assessed_at": False,
                "forwarder_risk_policy_version": False,
                "forwarder_risk_address_fingerprint": False,
                "forwarder_risk_override_reason": False,
                "forwarder_risk_override_by": False,
                "forwarder_risk_override_at": False,
            })
        return result

    def _forwarder_apply_risk_assessment(
        self, status, reason_codes=None, policy_version=None,
        assessed_at=None, address_fingerprint=None,
    ):
        """Internal integration seam. Invoke only from a trusted server-side adapter."""
        self.ensure_one()
        if status not in {"green", "amber", "red", "queued", "unscored"}:
            raise UserError(_("Unsupported address risk status."))
        current_fingerprint = self._forwarder_current_address_fingerprint()
        fingerprint = address_fingerprint or current_fingerprint
        if status == "green" and fingerprint != current_fingerprint:
            raise UserError(_("The assessment refers to an outdated delivery address."))
        self.write({
            "forwarder_risk_status": status,
            "forwarder_risk_reason_codes": ",".join(reason_codes or []),
            "forwarder_risk_policy_version": policy_version or False,
            "forwarder_risk_assessed_at": assessed_at or fields.Datetime.now(),
            "forwarder_risk_address_fingerprint": fingerprint,
            "forwarder_risk_override_reason": False,
            "forwarder_risk_override_by": False,
            "forwarder_risk_override_at": False,
        })

    def action_forwarder_request_risk_assessment(self):
        """Stage a risk assessment request; provider dispatch is deliberately not wired yet."""
        for picking in self:
            picking.sudo().write({
                "forwarder_risk_status": "queued",
                "forwarder_risk_reason_codes": False,
                "forwarder_risk_assessed_at": False,
                "forwarder_risk_policy_version": False,
                "forwarder_risk_address_fingerprint": picking._forwarder_current_address_fingerprint(),
                "forwarder_risk_override_reason": False,
                "forwarder_risk_override_by": False,
                "forwarder_risk_override_at": False,
            })
            picking.message_post(body=_("Address risk assessment queued. External provider integration is not configured."))
        return True

    def action_forwarder_authorise_dispatch_override(self):
        self.ensure_one()
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_risk_manager"):
            raise AccessError(_("Only a risk manager may authorise a dispatch override."))
        # The reason is supplied through the dedicated wizard in a later UI increment.
        raise UserError(_("Use the risk override approval workflow with a mandatory reason. The approval wizard is not implemented yet."))

    def button_validate(self):
        blocked = self.filtered(
            lambda picking:
                picking.picking_type_code == "outgoing"
                and (
                    picking.forwarder_risk_status != "green"
                    or picking.forwarder_risk_address_fingerprint != picking._forwarder_current_address_fingerprint()
                )
                and not (
                    picking.forwarder_risk_override_reason
                    and picking.forwarder_risk_override_by
                    and picking.forwarder_risk_override_at
                )
        )
        if blocked:
            names = ", ".join(blocked.mapped("name"))
            raise UserError(_(
                "Dispatch blocked by the Address Risk Firewall for: %s. "
                "A current GREEN assessment or an authorised, reasoned override is required."
            ) % names)
        return super().button_validate()
