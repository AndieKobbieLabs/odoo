import uuid

from odoo import _, api, models
from odoo.exceptions import AccessError, UserError


class ForwarderMobileApi(models.AbstractModel):
    _name = "forwarder.mobile.api"
    _description = "Allowlisted Native Operations API"

    @api.model
    def get_my_operations_context(self):
        user = self.env.user
        companies = user.company_ids
        return {
            "user": {"id": user.id, "name": user.name},
            "companies": [{"id": company.id, "name": company.name} for company in companies],
            "active_company_id": self.env.company.id,
            "capabilities": {
                "warehouse": user.has_group("stock.group_stock_user"),
                "rider": user.has_group("stock.group_stock_user"),
            },
            "api_contract": "v1",
        }

    @api.model
    def list_my_pickings(self, mode="warehouse", limit=50, offset=0):
        if mode not in ("warehouse", "rider"):
            raise UserError(_("Unsupported operations mode."))
        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise UserError(_("Limit must be between 1 and 100."))
        if not isinstance(offset, int) or offset < 0:
            raise UserError(_("Offset must be non-negative."))
        domain = [("company_id", "in", self.env.user.company_ids.ids),
                  ("picking_type_code", "=", "outgoing"),
                  ("state", "not in", ["done", "cancel"])]
        if mode == "rider":
            domain.append(("user_id", "=", self.env.uid))
        pickings = self.env["stock.picking"].search(domain, limit=limit, offset=offset, order="scheduled_date, id")
        return [{
            "id": p.id, "name": p.name, "state": p.state,
            "scheduled_date": p.scheduled_date.isoformat() if p.scheduled_date else None,
            "partner_name": p.partner_id.name,
            "risk_status": p.forwarder_risk_status,
            "risk_reasons": p.forwarder_risk_reason_codes,
            "company_id": p.company_id.id,
        } for p in pickings]

    @api.model
    def queue_address_assessment(self, picking_id, idempotency_key=None):
        if not isinstance(picking_id, int):
            raise UserError(_("Invalid picking identifier."))
        picking = self.env["stock.picking"].search([
            ("id", "=", picking_id), ("company_id", "in", self.env.user.company_ids.ids),
            ("picking_type_code", "=", "outgoing"),
        ], limit=1)
        if not picking:
            raise AccessError(_("The requested operation is not available."))
        return picking.with_context(forwarder_api=True).action_forwarder_request_risk_assessment(
            idempotency_key=idempotency_key or str(uuid.uuid4())
        )
