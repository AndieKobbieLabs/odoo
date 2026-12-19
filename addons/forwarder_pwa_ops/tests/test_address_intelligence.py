from odoo.tests import TransactionCase, tagged

from ..services.address_intelligence import assess_address, sanitise_carrier_lines


@tagged("post_install", "-at_install")
class TestForwarderAddressIntelligence(TransactionCase):

    def test_carrier_line_overflow_is_never_silently_lost(self):
        result = sanitise_carrier_lines(["Apartment 12, West Wing, Building 4"], max_length=18)
        self.assertTrue(result["requires_review"])
        self.assertTrue(result["overflow"])
        self.assertLessEqual(len(result["lines"][0]), 18)

    def test_dummy_postcode_requires_review(self):
        result = assess_address({
            "street": "10 Example Road", "city": "Lagos", "zip": "00000", "country": "Nigeria"
        }, "+2348012345678")
        self.assertEqual(result["status"], "amber")
        self.assertIn("DUMMY_POSTCODE", result["reason_codes"])

    def test_missing_phone_is_red(self):
        result = assess_address({
            "street": "10 Example Road", "city": "Lagos", "zip": "100001", "country": "Nigeria"
        }, None)
        self.assertEqual(result["status"], "red")
        self.assertIn("PHONE_MISSING_OR_INVALID", result["reason_codes"])

    def test_landmark_only_address_is_amber(self):
        result = assess_address({
            "street": "Blue gate opposite the filling station", "city": "Lagos",
            "zip": "100001", "country": "Nigeria"
        }, "+2348012345678")
        self.assertEqual(result["status"], "amber")
        self.assertIn("LANDMARK_BASED_ADDRESS", result["reason_codes"])
