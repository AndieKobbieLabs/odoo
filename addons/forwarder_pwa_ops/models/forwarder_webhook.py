from odoo import fields, models


class ForwarderWebhookEvent(models.Model):
    _name = "forwarder.webhook.event"
    _description = "Forwarder Signed Webhook Event"
    _order = "create_date desc"

    event_id = fields.Char(required=True, index=True, copy=False)
    company_id = fields.Many2one("res.company", required=True, index=True)
    event_type = fields.Char(required=True)
    payload_hash = fields.Char(required=True)
    processed_at = fields.Datetime()
    state = fields.Selection([("received", "Received"), ("processed", "Processed"), ("rejected", "Rejected")],
                             default="received", required=True)

    _event_unique = models.Constraint("unique(company_id, event_id)", "Webhook event has already been received.")
