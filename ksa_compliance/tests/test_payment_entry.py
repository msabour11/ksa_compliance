import frappe

from ksa_compliance.tests.case import ZatcaTestCase


class TestPaymentEntry(ZatcaTestCase):
    def test_bank_reference_is_not_in_the_tax_withholding_section(self):
        """ERPNext requires the reference of bank payments, and hides the tax withholding section by default."""
        section = None
        sections = {}
        for field in frappe.get_meta('Payment Entry').fields:
            if field.fieldtype == 'Section Break':
                section = field
            sections[field.fieldname] = section
        for fieldname in ('reference_no', 'reference_date'):
            self.assertNotIn('apply_tds', sections[fieldname].depends_on or '')
