from odoo.exceptions import UserError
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
        })
        cls.outgoing_type = cls.env.ref("stock.picking_type_out")
        cls.picking = cls.env["stock.picking"].create({
            "picking_type_id": cls.outgoing_type.id,
            "location_id": cls.outgoing_type.default_location_src_id.id,
            "location_dest_id": cls.outgoing_type.default_location_dest_id.id,
            "partner_id": cls.customer.id,
        })

    def test_unscored_outgoing_picking_is_blocked(self):
        with self.assertRaises(UserError):
            self.picking.button_validate()

    def test_queued_outgoing_picking_is_blocked(self):
        self.picking.action_forwarder_request_risk_assessment()
        self.assertEqual(self.picking.forwarder_risk_status, "queued")
        with self.assertRaises(UserError):
            self.picking.button_validate()

    def test_green_for_current_address_passes_risk_gate(self):
        fingerprint = self.picking._forwarder_current_address_fingerprint()
        self.picking.sudo()._forwarder_apply_risk_assessment(
            "green",
            reason_codes=[],
            policy_version="test-policy-1",
            address_fingerprint=fingerprint,
        )
        self.assertEqual(self.picking.forwarder_risk_status, "green")
        # This test exercises the gate only; normal stock validation may still
        # return a backorder/immediate-transfer action depending on test data.
        result = self.picking.button_validate()
        self.assertTrue(result is True or isinstance(result, dict))

    def test_address_change_invalidates_assessment(self):
        fingerprint = self.picking._forwarder_current_address_fingerprint()
        self.picking.sudo()._forwarder_apply_risk_assessment(
            "green",
            policy_version="test-policy-1",
            address_fingerprint=fingerprint,
        )
        self.customer.write({"street": "11 Changed Street"})
        with self.assertRaises(UserError):
            self.picking.button_validate()
