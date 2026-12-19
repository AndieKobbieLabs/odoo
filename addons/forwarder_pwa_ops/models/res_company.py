import uuid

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
    forwarder_whatsapp_flow_name = fields.Char(string="WhatsApp Flow Name")
    forwarder_require_pod = fields.Boolean(
        string="Require POD Before Rider Marks Delivered",
        default=True,
    )
    forwarder_risk_gate_enabled = fields.Boolean(
        string="Enforce Pre-Dispatch Risk Gate",
        default=False,
        help="Enable only after risk provider, carrier policies and exception procedures are validated.",
    )
    forwarder_risk_policy_version = fields.Char(default="v1")
    forwarder_risk_service_url = fields.Char(string="Risk Firewall HTTPS URL")
    forwarder_risk_service_secret = fields.Char(
        string="Risk Firewall HMAC Secret", groups="base.group_system",
        help="Tenant-specific secret shared with the risk service. Store and rotate securely.",
    )

    def _bump_forwarder_risk_policy_version(self):
        for company in self:
            current = company.forwarder_risk_policy_version or "v1"
            company.sudo().write({
                "forwarder_risk_policy_version": "%s-%s" % (current, uuid.uuid4().hex[:8]),
            })
