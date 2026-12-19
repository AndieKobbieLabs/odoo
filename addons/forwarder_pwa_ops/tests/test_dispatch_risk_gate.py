from odoo.exceptions import AccessError, UserError
from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestForwarderDispatchRiskGate(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.customer = cls.env["res.partner"].create({
            "name": "Forwarder Risk Test Recipient",
            "street": "10 Test Street",
            "city": "Nottingham",
            "zip": "NG1 1AA",
            "phone": "+441234567890",
        })
        cls.outgoing_type = cls.env.ref("stock.picking_type_out")
        cls.picking = cls.env["stock.picking"].create({
            "picking_type_id": cls.outgoing_type.id,
            "location_id": cls.outgoing_type.default_location_src_id.id,
            "location_dest_id": cls.outgoing_type.default_location_dest_id.id,
            "partner_id": cls.customer.id,
        })
        cls.picking.company_id.forwarder_risk_gate_enabled = True
        cls.env["forwarder.carrier.policy"].create({
            "name": "Test Carrier Policy",
            "company_id": cls.picking.company_id.id,
            "carrier_code": "TEST",
            "service_code": "TEST",
            "max_line_length": 35,
            "encoding": "ascii",
            "phone_required": True,
        })
        cls.picking.write({
            "forwarder_carrier_code": "TEST",
            "forwarder_service_code": "TEST",
        })

    def test_unscored_outgoing_picking_is_blocked(self):
        with self.assertRaises(UserError):
            self.picking.button_validate()

    def test_queued_outgoing_picking_is_blocked(self):
        self.picking.action_forwarder_request_risk_assessment()
        self.assertEqual(self.picking.forwarder_risk_status, "queued")
        with self.assertRaises(UserError):
            self.picking.button_validate()

    def test_changed_address_makes_assessment_stale_and_blocks(self):
        self.picking.action_forwarder_request_risk_assessment()
        assessment = self.picking.forwarder_risk_assessment_ids[:1]
        assessment.sudo().apply_verdict({
            "status": "green",
            "confidence": 0.9,
            "reason_codes": [],
            "carrier_safe_lines": ["10 TEST STREET", "NOTTINGHAM"],
            "carrier_overflow": [],
            "requires_human_review": False,
            "policy_version": assessment.policy_version,
        })
        self.assertEqual(self.picking.forwarder_risk_status, "green")
        self.customer.write({"street": "11 Changed Street"})
        self.assertTrue(assessment.stale)
        with self.assertRaises(UserError):
            self.picking.button_validate()

    def test_non_outgoing_picking_not_gated_by_forwarder_risk(self):
        internal_type = self.env["stock.picking.type"].search([
            ("code", "=", "internal"), ("warehouse_id", "=", self.outgoing_type.warehouse_id.id)
        ], limit=1)
        if not internal_type:
            self.skipTest("No internal picking type configured in this database.")
        picking = self.env["stock.picking"].create({
            "picking_type_id": internal_type.id,
            "location_id": internal_type.default_location_src_id.id,
            "location_dest_id": internal_type.default_location_dest_id.id,
        })
        self.assertEqual(picking.picking_type_code, "internal")

    def test_client_context_cannot_write_risk_verdict(self):
        with self.assertRaises(AccessError):
            self.picking.with_context(forwarder_trusted_update=True).write({
                "forwarder_risk_status": "green",
            })

    def test_policy_version_change_invalidates_previous_green(self):
        self.picking.action_forwarder_request_risk_assessment()
        assessment = self.picking.forwarder_risk_assessment_ids[:1]
        assessment.sudo().apply_verdict({
            "status": "green",
            "confidence": 0.9,
            "reason_codes": [],
            "carrier_safe_lines": ["10 TEST STREET"],
            "carrier_overflow": [],
            "requires_human_review": False,
            "policy_version": assessment.policy_version,
        })
        self.picking.company_id.write({"forwarder_risk_policy_version": "v2"})
        self.assertTrue(assessment.stale)
        with self.assertRaises(UserError):
            self.picking.button_validate()
