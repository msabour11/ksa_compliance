from ksa_compliance.tests.case import ZatcaTestCase, build_invoice_xml
from ksa_compliance.tests.fixtures import make_invoice
from ksa_compliance.tests.invoice_xml import InvoiceXml
from ksa_compliance.tests.scenarios import SCENARIOS
from ksa_compliance.tests.test_booked_amounts import booked


class TestCreditNotes(ZatcaTestCase):
    def test_payable_amount_is_the_rounded_total(self):
        adjustments = set()
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario.name):
                invoice = make_invoice(scenario, self.tax_templates)
                invoice.disable_rounded_total = 0
                invoice.save()
                adjustments.add((scenario.is_return, invoice.rounding_adjustment > 0))
                xml = InvoiceXml(build_invoice_xml(invoice))
                self.assertEqual(xml.bt115_payable_amount, booked(invoice.rounded_total))
        self.assertEqual(len(adjustments), 4, 'Expected invoices and credit notes rounded both up and down')

    def test_reason_is_always_reported(self):
        """BR-KSA-17"""
        scenario = next(scenario for scenario in SCENARIOS if scenario.is_return)
        for reason, expected in ((None, 'Return of goods'), ('  ', 'Return of goods'), ('Damaged', 'Damaged')):
            with self.subTest(reason=reason):
                invoice = make_invoice(scenario, self.tax_templates)
                invoice.custom_return_reason = reason
                invoice.save()
                self.assertEqual(InvoiceXml(build_invoice_xml(invoice)).instruction_note, expected)
