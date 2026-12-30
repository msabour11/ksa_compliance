from ksa_compliance.tests.case import ZatcaTestCase, build_invoice_xml
from ksa_compliance.tests.fixtures import make_invoice
from ksa_compliance.tests.invoice_xml import InvoiceXml
from ksa_compliance.tests.scenarios import SCENARIOS
from ksa_compliance.tests.test_booked_amounts import booked


class TestBrCo11(ZatcaTestCase):
    """BR-CO-11: Sum of allowances on document level (BT-107) = Σ Document level allowance amount (BT-92)."""

    def assert_allowances_add_up(self, xml: InvoiceXml):
        self.assertEqual(sum(xml.bt92_allowances), xml.bt107_allowance_total)
        self.assertGreaterEqual(min(xml.bt92_allowances), 0)
        # BR-CO-10 and BR-CO-13
        self.assertEqual(sum(xml.bt131_line_net_amounts), xml.bt106_sum_of_line_net_amounts)
        self.assertEqual(
            xml.bt106_sum_of_line_net_amounts - xml.bt107_allowance_total,
            xml.bt109_tax_exclusive_amount,
        )

    def test_no_allowance_without_a_discount(self):
        def check(xml: InvoiceXml):
            self.assert_allowances_add_up(xml)
            self.assertEqual(xml.bt107_allowance_total, 0)

        self.assert_each_scenario(check)

    def test_discounts_add_up(self):
        for scenario in SCENARIOS:
            for apply_on in ('Net Total', 'Grand Total'):
                with self.subTest(scenario=scenario.name, apply_on=apply_on):
                    invoice = make_invoice(scenario, self.tax_templates)
                    invoice.apply_discount_on = apply_on
                    invoice.discount_amount = -3.33 if scenario.is_return else 3.33
                    invoice.save()
                    xml = InvoiceXml(build_invoice_xml(invoice))
                    self.assert_allowances_add_up(xml)
                    self.assertGreater(xml.bt107_allowance_total, 0)
                    self.assertEqual(xml.bt109_tax_exclusive_amount, booked(invoice.net_total))
