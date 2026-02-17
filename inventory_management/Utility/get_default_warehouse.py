import frappe
from frappe.model.document import Document

@frappe.whitelist()
def get_default_warehouse(item,company):
	warehouse=frappe.db.get_value("Default Warehouse",{
		"parent":item,
		"company":company
	},"warehouse")
	return warehouse