from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    forwarder_host = fields.Char(
        string="Forwarder Workspace Host",
        index=True,
        help="Canonical hostname only, without scheme or path.",
    )
    forwarder_app_name = fields.Char(string="Operations App Name")
    forwarder_brand_primary = fields.Char(string="Primary Brand", default="#714B67")
    forwarder_brand_secondary = fields.Char(string="Secondary Brand", default="#017E84")
    forwarder_whatsapp_enabled = fields.Boolean(default=False)
    forwarder_risk_policy_version = fields.Char(default="v1")
