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
    def get_my_operations_context(self, company_id=None):
        user = self.env.user
        selected_company_id = company_id or self.env.company.id
        if selected_company_id not in user.company_ids.ids:
            raise AccessError(_("The selected workspace is not available to this account."))
        company = self.env["res.company"].browse(selected_company_id)
        return {
            "user": {"id": user.id, "name": user.name},
            "companies": [{"id": c.id, "name": c.name} for c in user.company_ids],
            "active_company_id": company.id,
            "branding": {
                "app_name": company.forwarder_app_name or company.name,
                "primary": company.forwarder_brand_primary or "#714B67",
                "secondary": company.forwarder_brand_secondary or "#017E84",
            },
            "capabilities": {
                "warehouse": user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"),
                "rider": user.has_group("forwarder_pwa_ops.group_forwarder_rider"),
            },
            "api_contract": "v1",
        }

    @api.model
    def list_my_pickings(self, mode="warehouse", limit=50, offset=0, company_id=None):
        user = self.env.user
        if mode == "warehouse" and not user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse access is not enabled for this account."))
        if mode == "rider" and not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
            raise AccessError(_("Rider access is not enabled for this account."))
        if mode not in ("warehouse", "rider"):
            raise UserError(_("Unsupported operations mode."))
        if not isinstance(limit, int) or not 1 <= limit <= 100 or not isinstance(offset, int) or offset < 0:
            raise UserError(_("Invalid pagination values."))
        selected_company_id = company_id or self.env.company.id
        if selected_company_id not in user.company_ids.ids:
            raise AccessError(_("The selected workspace is not available to this account."))
        domain = [
            ("company_id", "=", selected_company_id),
            ("picking_type_code", "=", "outgoing"),
            ("state", "not in", ["done", "cancel"]),
        ]
        if mode == "rider":
            domain.append(("forwarder_rider_id", "=", user.id))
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
    def resolve_transfer_reference(self, barcode, company_id=None, mode="warehouse"):
        user = self.env.user
        if mode == "warehouse" and not user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse access is not enabled for this account."))
        if mode == "rider" and not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
            raise AccessError(_("Rider access is not enabled for this account."))
        if not isinstance(barcode, str) or not barcode.strip() or len(barcode) > 128:
            raise UserError(_("Invalid barcode value."))
        selected_company_id = company_id or self.env.company.id
        if selected_company_id not in user.company_ids.ids:
            raise AccessError(_("The selected workspace is not available to this account."))
        domain = [
            ("name", "=", barcode.strip()),
            ("company_id", "=", selected_company_id),
            ("picking_type_code", "=", "outgoing"),
            ("state", "not in", ["done", "cancel"]),
        ]
        if mode == "rider":
            domain.append(("user_id", "=", user.id))
        picking = self.env["stock.picking"].search(domain, limit=1)
        if not picking:
            return {"matched": False, "supported_reference": "stock.picking.name"}
        return {"matched": True, "picking_id": picking.id, "name": picking.name,
                "company_id": picking.company_id.id}

    @api.model
    def get_picking_detail(self, picking_id, company_id=None, mode="warehouse"):
        picking = self._get_authorised_picking(picking_id, company_id)
        user = self.env.user
        if mode == "rider":
            if not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
                raise AccessError(_("Rider access is not enabled for this account."))
            if picking.forwarder_rider_id != user:
                raise AccessError(_("This transfer is not assigned to your rider account."))
        elif mode == "warehouse":
            if not user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
                raise AccessError(_("Warehouse access is not enabled for this account."))
        else:
            raise UserError(_("Unsupported operations mode."))
        return {
            "id": picking.id, "name": picking.name, "state": picking.state,
            "risk_status": picking.forwarder_risk_status,
            "risk_reasons": picking.forwarder_risk_reason_codes,
            "recipient": picking.partner_id.name,
            "recipient_phone": picking.partner_id.mobile or picking.partner_id.phone,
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
                    "access_notes": picking.partner_id.forwarder_door_access_notes,
                    "verified_at": picking.partner_id.forwarder_door_verified_at.isoformat() if picking.partner_id.forwarder_door_verified_at else None,
                },
            },
        }

    @api.model
    def _get_authorised_picking(self, picking_id, company_id=None):
        if not isinstance(picking_id, int):
            raise UserError(_("Invalid picking identifier."))
        selected_company_id = company_id or self.env.company.id
        if selected_company_id not in self.env.user.company_ids.ids:
            raise AccessError(_("The selected workspace is not available to this account."))
        picking = self.env["stock.picking"].search([
            ("id", "=", picking_id),
            ("company_id", "=", selected_company_id),
            ("picking_type_code", "=", "outgoing"),
        ], limit=1)
        if not picking:
            raise AccessError(_("The requested operation is not available."))
        return picking

    @api.model
    def queue_address_assessment(self, picking_id, idempotency_key=None, company_id=None):
        picking = self._get_authorised_picking(picking_id, company_id)
        if not self.env.user.has_group("forwarder_pwa_ops.group_forwarder_warehouse"):
            raise AccessError(_("Warehouse permission is required for risk triage."))
        key = idempotency_key or str(uuid.uuid4())
        if not isinstance(key, str) or not key.strip() or len(key) > 128:
            raise UserError(_("Invalid assessment idempotency key."))
        picking.action_forwarder_request_risk_assessment(key.strip())
        return {"queued": True, "idempotency_key": key}

    @api.model
    def preview_carrier_address(self, picking_id, carrier_code, service_code="*", company_id=None):
        picking = self._get_authorised_picking(picking_id, company_id)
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
        result["policy_version"] = picking.company_id.forwarder_risk_policy_version or "v1"
        if not policy:
            result["status"] = "amber"
            result["reason_codes"] = list(result["reason_codes"]) + ["CARRIER_POLICY_NOT_CONFIGURED"]
            result["requires_human_review"] = True
        return result

    @api.model
    def start_recipient_verification(self, picking_id, company_id=None):
        picking = self._get_authorised_picking(picking_id, company_id)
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
        flow_name = company.forwarder_whatsapp_flow_name
        if not flow_name:
            raise UserError(_("The WhatsApp Flow name has not been configured."))
        Verification = self.env["forwarder.recipient.verification"].sudo()
        existing = Verification.search([
            ("company_id", "=", company.id),
            ("picking_id", "=", picking.id),
            ("status", "in", ["queued", "sent"]),
            ("expires_at", ">", fields.Datetime.now()),
        ], limit=1)
        if existing:
            return {"verification_id": existing.id, "state": existing.status, "provider_sent": existing.status == "sent"}
        challenge_ref = secrets.token_urlsafe(32)
        verification = Verification.create({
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

    @api.model
    def submit_pod_evidence(self, picking_id, evidence_type, file_name, mime_type, content_base64,
                            latitude=None, longitude=None, company_id=None):
        import base64
        import binascii
        import hashlib
        import re

        picking = self._get_authorised_picking(picking_id, company_id)
        user = self.env.user
        if not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
            raise AccessError(_("Rider permission is required to submit delivery evidence."))
        if picking.forwarder_rider_id != user:
            raise AccessError(_("This transfer is not assigned to your rider account."))
        if picking.state in ("done", "cancel"):
            raise UserError(_("Evidence cannot be added to a completed or cancelled transfer."))
        if evidence_type not in ("photo", "signature"):
            raise UserError(_("Unsupported evidence type."))
        if mime_type not in ("image/jpeg", "image/png"):
            raise UserError(_("Only JPEG and PNG evidence is accepted."))
        if not isinstance(content_base64, str) or len(content_base64) > 2800000:
            raise UserError(_("Evidence exceeds the 2 MB upload limit."))
        try:
            raw = base64.b64decode(content_base64, validate=True)
        except (binascii.Error, ValueError):
            raise UserError(_("Evidence payload is not valid base64."))
        if not raw or len(raw) > 2 * 1024 * 1024:
            raise UserError(_("Evidence must be between 1 byte and 2 MB."))
        if mime_type == "image/jpeg" and not raw.startswith(b"\\xff\\xd8\\xff"):
            raise UserError(_("JPEG file signature does not match its declared content type."))
        if mime_type == "image/png" and not raw.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):
            raise UserError(_("PNG file signature does not match its declared content type."))
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", file_name or "pod-evidence")
        attachment = self.env["ir.attachment"].sudo().create({
            "name": safe_name[:128],
            "type": "binary",
            "datas": content_base64,
            "mimetype": mime_type,
            "res_model": "stock.picking",
            "res_id": picking.id,
            "public": False,
        })
        lat = float(latitude) if latitude is not None else None
        lon = float(longitude) if longitude is not None else None
        if (lat is None) != (lon is None):
            raise UserError(_("Latitude and longitude must be supplied together."))
        if lat is not None and not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise UserError(_("GPS coordinates are outside valid ranges."))
        evidence = self.env["forwarder.pod.evidence"].sudo().create({
            "company_id": picking.company_id.id,
            "picking_id": picking.id,
            "evidence_type": evidence_type,
            "attachment_id": attachment.id,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "mime_type": mime_type,
            "byte_size": len(raw),
            "captured_at": fields.Datetime.now(),
            "latitude": lat,
            "longitude": lon,
            "uploaded_by": user.id,
        })
        picking.message_post(
            body=_("Delivery evidence uploaded (%(kind)s).", kind=evidence_type),
            attachment_ids=[attachment.id],
            subtype_xmlid="mail.mt_note",
        )
        return {"evidence_id": evidence.id, "sha256": evidence.sha256, "uploaded": True}

    @api.model
    def record_delivery_outcome(self, picking_id, outcome, reason=None, latitude=None, longitude=None, company_id=None):
        picking = self._get_authorised_picking(picking_id, company_id)
        user = self.env.user
        if not user.has_group("forwarder_pwa_ops.group_forwarder_rider"):
            raise AccessError(_("Rider permission is required to record a delivery outcome."))
        if picking.user_id != user:
            raise AccessError(_("This transfer is not assigned to your rider account."))
        if picking.state in ("done", "cancel"):
            raise UserError(_("A completed or cancelled transfer cannot receive another delivery outcome."))
        allowed = {"delivered", "failed_no_answer", "failed_bad_door", "failed_access", "refused", "other"}
        if outcome not in allowed:
            raise UserError(_("Unsupported delivery outcome."))
        if outcome == "delivered" and picking.company_id.forwarder_require_pod:
            evidence_count = self.env["forwarder.pod.evidence"].sudo().search_count([
                ("picking_id", "=", picking.id), ("company_id", "=", picking.company_id.id),
            ])
            if not evidence_count:
                raise UserError(_("Capture proof of delivery before recording a delivered outcome."))
        if outcome != "delivered" and len((reason or "").strip()) < 5:
            raise UserError(_("A short explanation is required for an unsuccessful attempt."))
        lat = float(latitude) if latitude is not None else None
        lon = float(longitude) if longitude is not None else None
        if (lat is None) != (lon is None):
            raise UserError(_("Latitude and longitude must be supplied together."))
        if lat is not None and not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise UserError(_("GPS coordinates are outside valid ranges."))
        record = self.env["forwarder.delivery.outcome"].sudo().create({
            "company_id": picking.company_id.id,
            "picking_id": picking.id,
            "outcome": outcome,
            "reason": reason,
            "latitude": lat,
            "longitude": lon,
            "recorded_by": user.id,
        })
        picking.message_post(body=_("Rider recorded delivery outcome: %(outcome)s. %(reason)s",
                                    outcome=outcome, reason=reason or ""))
        return {"outcome_id": record.id, "recorded": True}
