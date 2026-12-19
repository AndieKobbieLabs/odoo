from odoo import fields, models


class ForwarderPodEvidence(models.Model):
    _name = "forwarder.pod.evidence"
    _description = "Forwarder Proof of Delivery Evidence"
    _order = "create_date desc"

    company_id = fields.Many2one("res.company", required=True, index=True)
    picking_id = fields.Many2one("stock.picking", required=True, ondelete="cascade", index=True)
    evidence_type = fields.Selection([("photo", "Delivery Photo"), ("signature", "Recipient Signature")],
                                     required=True)
    attachment_id = fields.Many2one("ir.attachment", required=True, ondelete="restrict")
    sha256 = fields.Char(required=True, index=True)
    mime_type = fields.Char(required=True)
    byte_size = fields.Integer(required=True)
    captured_at = fields.Datetime(required=True)
    latitude = fields.Float(digits=(9, 6))
    longitude = fields.Float(digits=(9, 6))
    uploaded_by = fields.Many2one("res.users", required=True)


class ForwarderDeliveryOutcome(models.Model):
    _name = "forwarder.delivery.outcome"
    _description = "Forwarder Delivery Attempt Outcome"
    _order = "attempted_at desc"

    company_id = fields.Many2one("res.company", required=True, index=True)
    picking_id = fields.Many2one("stock.picking", required=True, ondelete="cascade", index=True)
    outcome = fields.Selection([
        ("delivered", "Delivered"),
        ("failed_no_answer", "Recipient Unavailable"),
        ("failed_bad_door", "Address or Door Incorrect"),
        ("failed_access", "Access Not Possible"),
        ("refused", "Recipient Refused"),
        ("other", "Other"),
    ], required=True, index=True)
    reason = fields.Text()
    attempted_at = fields.Datetime(required=True, default=fields.Datetime.now)
    latitude = fields.Float(digits=(9, 6))
    longitude = fields.Float(digits=(9, 6))
    recorded_by = fields.Many2one("res.users", required=True)
