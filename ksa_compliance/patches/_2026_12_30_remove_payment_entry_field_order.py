import frappe


def execute():
    """Drop the Payment Entry field order we used to ship.

    It predates ERPNext v16, where it moves the bank reference fields into the hidden tax withholding section, so bank
    payments can't be saved. Our custom fields are positioned by their `insert_after` instead.
    """
    frappe.db.delete('Property Setter', {'doc_type': 'Payment Entry', 'property': 'field_order'})
    frappe.clear_cache(doctype='Payment Entry')
