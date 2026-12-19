import uuid
import secrets
from datetime import timedelta

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError

from ..services.address_intelligence import assess_address


class ForwarderMobileApi(models.Model):
    _name = "forwarder.mobile.api"
    _description = "Allowlisted Native Operations API"

    @api.model
    def get_my_operations_context(self):
        user = self.env.user
        return {
            "user": {"id": user.id, "name": user.name},
            "companies": [{"id": c.id, "name": c.name} for c in user.company_ids],
            "active_company_id": self.env.company.id,
            "branding": {
                "app_name": self.env.company.forwarder_app_name or self.env.company.name,
                "primary": self.env.company.forwarder_brand_primary or "#714B67",
                "secondary": self.env.company.forwarder_brand_secondary or "#017E84",
            },
            "capabilities": {
                "warehouse": user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"),
                "rider": user.has_group("forwarder_pwa_ops.group_forwarder_rider"),
            },
            "api_contract": "v1",
        }

    @api.model
    def list_my_pickings(self, mode="warehouse", limit=50, offset=0):
        user = self.env.user
        if mode == "warehouse" and not user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse access is not enabled for this account."))
        if mode == "rider" and not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
            raise AccessError(_("Rider access is not enabled for this account."))
        if mode not in ("warehouse", "rider"):
            raise UserError(_("Unsupported operations mode."))
        if not isinstance(limit, int) or not 1 <= limit <= 100 or not isinstance(offset, int) or offset < 0:
            raise UserError(_("Invalid pagination values."))
        domain = [
            ("company_id", "in", user.company_ids.ids),
            ("picking_type_code", "=", "outgoing"),
            ("state", "not in", ["done", "cancel"]),
        ]
        if mode == "rider":
            domain.append(("user_id", "=", user.id))
        records = self.env["stock.picking"].search(domain, limit=limit, offset=offset, order="scheduled_date, id")
        return [{
            "id": p.id, "name": p.name, "state": p.state,
            "scheduled_date": p.scheduled_date.isoformat() if p.scheduled_date else None,
            "partner_name": p.partner_id.name,
            "risk_status": p.forwarder_risk_status,
            "risk_reasons": p.forwarder_risk_reason_codes,
            "company_id": p.company_id.id,
        } for p in records]

    @api.model
    def get_picking_detail(self, picking_id):
        picking = self._get_authorised_picking(picking_id)
        return {
            "id": picking.id, "name": picking.name, "state": picking.state,
            "risk_status": picking.forwarder_risk_status,
            "risk_reasons": picking.forwarder_risk_reason_codes,
            "recipient": picking.partner_id.name,
            "address": {
                "street": picking.partner_id.street,
                "street2": picking.partner_id.street2,
                "city": picking.partner_id.city,
                "postcode": picking.partner_id.zip,
                "country": picking.partner_id.country_id.name,
                "door": {
                    "latitude": picking.partner_id.forwarder_door_latitude,
                    "longitude": picking.partner_id.forwarder_door_longitude,
                    "gate": picking.partner_id.forwarder_door_gate,
                    "floor": picking.partner_id.forwarder_door_floor,
                    "unit": picking.partner_id.forwarder_door_unit,
                    "care_of": picking.partner_id.forwarder_door_care_of,
                    "verified_at": picking.partner_id.forwarder_door_verified_at.isoformat() if picking.partner_id.forwarder_door_verified_at else None,
                },
            },
        }

    @api.model
    def _get_authorised_picking(self, picking_id):
        if not isinstance(picking_id, int):
            raise UserError(_("Invalid picking identifier."))
        picking = self.env["stock.picking"].search([
            ("id", "=", picking_id),
            ("company_id", "in", self.env.user.company_ids.ids),
            ("picking_type_code", "=", "outgoing"),
        ], limit=1)
        if not picking:
            raise AccessError(_("The requested operation is not available."))
        return picking

    @api.model
    def queue_address_assessment(self, picking_id, idempotency_key=None):
        picking = self._get_authorised_picking(picking_id)
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse permission is required for risk triage."))
        return picking.action_forwarder_request_risk_assessment(idempotency_key or str(uuid.uuid4()))

    @api.model
    def preview_carrier_address(self, picking_id, carrier_code, service_code="*"):
        picking = self._get_authorised_picking(picking_id)
        policy = self.env["forwarder.carrier.policy"].search([
            ("company_id", "=", picking.company_id.id),
            ("carrier_code", "=", carrier_code),
            ("service_code", "in", [service_code, "*"]),
            ("active", "=", True),
        ], order="service_code desc", limit=1)
        address = {
            "street": picking.partner_id.street, "street2": picking.partner_id.street2,
            "city": picking.partner_id.city, "zip": picking.partner_id.zip,
            "country": picking.partner_id.country_id.name,
        }
        result = assess_address(address, picking.partner_id.mobile or picking.partner_id.phone,
                                carrier_code, service_code, policy)
        result["policy_found"] = bool(policy)
        result["policy_name"] = policy.name if policy else None
        if not policy:
            result["status"] = "amber"
            result["reason_codes"] = list(result["reason_codes"]) + ["CARRIER_POLICY_NOT_CONFIGURED"]
            result["requires_human_review"] = True
        return result

    @api.model
    def start_recipient_verification(self, picking_id):
        picking = self._get_authorised_picking(picking_id)
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse permission is required to request recipient verification."))
        if picking.forwarder_risk_status != "amber":
            raise UserError(_("Recipient verification is only requested for AMBER parcels."))
        company = picking.company_id
        if not company.forwarder_whatsapp_enabled:
            raise UserError(_("WhatsApp is not enabled for this forwarder."))
        phone = picking.partner_id.mobile or picking.partner_id.phone
        if not phone:
            raise UserError(_("The recipient has no mobile or telephone number recorded."))
        flow_name = self.env["ir.config_parameter"].sudo().get_param("forwarder.whatsapp.flow_name")
        if not flow_name:
            raise UserError(_("The WhatsApp Flow name has not been configured."))
        challenge_ref = secrets.token_urlsafe(32)
        verification = self.env["forwarder.recipient.verification"].sudo().create({
            "company_id": company.id,
            "picking_id": picking.id,
            "status": "queued",
            "challenge_ref": challenge_ref,
            "recipient_phone": phone,
            "flow_name": flow_name,
            "expires_at": fields.Datetime.now() + timedelta(minutes=30),
        })
        self.env["forwarder.whatsapp.outbox"].sudo().create({
            "company_id": company.id,
            "picking_id": picking.id,
            "verification_id": verification.id,
            "recipient_phone": phone,
            "challenge_ref": challenge_ref,
            "template_name": flow_name,
            "state": "queued",
        })
        picking.message_post(body=_("Recipient address verification queued for WhatsApp. Delivery depends on a configured provider worker."))
        return {"verification_id": verification.id, "state": "queued", "provider_sent": False}
