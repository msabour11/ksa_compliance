import frappe
from frappe.utils import add_days, today

from ksa_compliance.ksa_compliance.report.zatca_integration_details.zatca_integration_details import (
    get_zatca_integration_details_data,
)
from ksa_compliance.tests.case import ZatcaTestCase
from ksa_compliance.tests.fixtures import COMPANY, make_invoice
from ksa_compliance.tests.scenarios import SCENARIOS


class TestIntegrationDetailsReport(ZatcaTestCase):
    def test_status_filter_keeps_the_other_filters(self):
        invoice = make_invoice(SCENARIOS[0], self.tax_templates).name
        for is_latest, status in ((0, 'Rejected'), (1, 'Accepted')):
            frappe.get_doc(
                {
                    'doctype': 'Sales Invoice Additional Fields',
                    'name': frappe.generate_hash(),
                    'invoice_doctype': 'Sales Invoice',
                    'sales_invoice': invoice,
                    'integration_status': status,
                    'is_latest': is_latest,
                }
            ).db_insert()

        def rows(status: str, company: str = COMPANY, date: str = today()) -> list[str]:
            filters = {'from_date_filter': date, 'to_date_filter': date, 'company_filter': company}
            data = get_zatca_integration_details_data({**filters, 'integration_status_filter': status})
            return [row.invoice_id for row in data]

        for status in ('All', 'Accepted'):
            with self.subTest(status=status):
                self.assertEqual(rows(status), [invoice])
                self.assertEqual(rows(status, company='Another Company'), [])
                self.assertEqual(rows(status, date=add_days(today(), -30)), [])
        self.assertEqual(rows('Rejected'), [], 'The rejected attempt was replaced by an accepted one')
