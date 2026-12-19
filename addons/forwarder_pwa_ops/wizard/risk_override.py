from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError


class ForwarderRiskOverrideWizard(models.TransientModel):
    _name = "forwarder.risk.override.wizard"
    _description = "Authorise Forwarder Dispatch Override"

    picking_id = fields.Many2one("stock.picking", required=True, readonly=True)
    reason = fields.Text(required=True)

    def action_confirm(self):
        self.ensure_one()
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_risk_manager"):
            raise AccessError(_("Only a Forwarder Risk Manager may approve an override."))
        picking = self.picking_id
        if picking.company_id not in self.env.user.company_ids:
            raise AccessError(_("You cannot approve an override for this company."))
        reason = (self.reason or "").strip()
        if len(reason) < 15:
            raise UserError(_("Provide an auditable reason of at least 15 characters."))
        if picking.picking_type_code != "outgoing" or picking.state in ("done", "cancel"):
            raise UserError(_("Only an active outgoing transfer can receive an override."))
        picking.sudo().write({
            "forwarder_risk_override_reason": reason,
            "forwarder_risk_override_by": self.env.user.id,
            "forwarder_risk_override_at": fields.Datetime.now(),
            "forwarder_risk_override_address_fingerprint": picking._forwarder_current_address_fingerprint(),
            "forwarder_risk_override_policy_version": picking.company_id.forwarder_risk_policy_version or "v1",
        })
        picking.message_post(
            body=_("Dispatch risk override approved by %(user)s. Reason: %(reason)s",
                   user=self.env.user.name, reason=reason),
            subtype_xmlid="mail.mt_note",
        )
        return {"type": "ir.actions.act_window_close"}
