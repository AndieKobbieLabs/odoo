from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    forwarder_door_latitude = fields.Float(digits=(9, 6), groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_longitude = fields.Float(digits=(9, 6), groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_access_notes = fields.Text(groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_floor = fields.Char(groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_unit = fields.Char(groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_gate = fields.Char(groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_care_of = fields.Char(groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_verified_at = fields.Datetime(readonly=True, groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse")
    forwarder_door_verification_source = fields.Selection(
        [("whatsapp", "WhatsApp"), ("rider", "Rider"), ("operator", "Operator")],
        readonly=True, groups="base.group_system,forwarder_pwa_ops.group_forwarder_rider,forwarder_pwa_ops.group_forwarder_warehouse",
    )
