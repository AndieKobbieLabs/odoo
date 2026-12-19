from odoo import fields, models


class ForwarderWhatsAppOutbox(models.Model):
    _name = "forwarder.whatsapp.outbox"
    _description = "Forwarder WhatsApp Flow Outbox"
    _order = "create_date"

    company_id = fields.Many2one("res.company", required=True, index=True)
    picking_id = fields.Many2one("stock.picking", required=True, ondelete="cascade", index=True)
    verification_id = fields.Many2one("forwarder.recipient.verification", required=True, ondelete="cascade", index=True)
    recipient_phone = fields.Char(required=True, groups="base.group_system,forwarder_pwa_ops.group_forwarder_risk_manager")
    challenge_ref = fields.Char(required=True, copy=False, groups="base.group_system,forwarder_pwa_ops.group_forwarder_risk_manager")
    template_name = fields.Char(required=True)
    state = fields.Selection([
        ("queued", "Queued"), ("sending", "Sending"), ("sent", "Sent"),
        ("failed", "Failed"), ("cancelled", "Cancelled"),
    ], default="queued", required=True, index=True)
    provider_message_id = fields.Char(index=True)
    attempt_count = fields.Integer(default=0)
    last_error = fields.Text()
