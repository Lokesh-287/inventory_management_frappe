# Copyright (c) 2026, Lokesh and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Purchase(Document):
	def validate(self):
		for row in self.items:
			if not row.qty:
				frappe.throw(f"for row {row.idx} enter the Quantity")
			if not row.warehouse :
				if self.warehouse:
					row.warehouse=self.warehouse
				else:
					frappe.throw(f"u does not select the warehouse in default and also not in row {row.idx}")
		self.total=self.calculate_total()
		
	
	def calculate_total(self):
		total=0
		for row in self.items:
			total+=row.amount
		return total
	
	def before_submit(self):
		self.validate_payment()

	def on_submit(self):
		for row in self.items:
			self.update_stock(row)
			

	def validate_payment(self):
		is_paid=frappe.db.exists(
			"Payment",
			{
				"voucher":"Purchase",
				"voucher_id":self.name,
				"company_name":self.company,
				"docstatus":1
			}
		)
		if(not is_paid):
			frappe.throw("You cant submit without Payment Done")
	
	
	def update_stock(self,row):
		existing_stock=frappe.db.exists("Bin",
			{
				"warehouse":row.warehouse,
				"item":row.item,
				"company_name":self.company
			})
		if existing_stock:
			bin=frappe.get_doc("Bin",existing_stock)
			bin.qty+=row.qty
			bin.save()
		else:
			bin = frappe.get_doc({
            "doctype": "Bin",
            "item": row.item,
            "warehouse": row.warehouse,
            "qty": row.qty,
			"company_name":self.company
            })
			bin.insert()
		stock_log=frappe.get_doc({
			"doctype":"Stock Ledger",
			"item":row.item,
			"warehouse":row.warehouse,
			"qty":row.qty,
			"company_name":self.company,
			"purchase_id":self.name
		})
		stock_log.insert()

	def on_cancel(self):
		for row in self.items:
			self.reverse_stock(row)
		self.cancel_payment()
		
	def cancel_payment(self):
		payment=frappe.db.exists("Payment",{
			"voucher_id":self.name}
			)
		if not payment:
			frappe.throw("NO PAYMENT ")
		doc=frappe.get_doc("Payment",{
			"voucher_id":self.name
		})
		doc.cancel()
		
	def reverse_stock(self, row):
		existing_stock = frappe.db.exists(
        "Bin",
        {
			"warehouse": row.warehouse,
			  "item": row.item,
			  "company_name":self.company
		}
    )
		if existing_stock:
			stock_doc = frappe.get_doc("Bin", existing_stock)
			stock_doc.qty -= row.qty
			stock_doc.save()
		stock_log=frappe.get_doc({
			"doctype":"Stock Ledger",
			"item":row.item,
			"warehouse":row.warehouse,
			"qty":-row.qty,
			"company_name":self.company,
			"purchase_id":self.name
		})
		stock_log.insert()


		


@frappe.whitelist()
def get_default_warehouse(item,company):
	warehouse=frappe.db.get_value("Default Warehouse",{
		"parent":item,
		"company":company
	},"warehouse")
	return warehouse

# @frappe.whitelist()
# def check_stock_avaliable(purchase):
# 		for row in purchase.items:
# 			existing_stock=frappe.db.exists("Bin",{
# 				"item":row.item,
# 				"company_name":purchase.company,
# 				"warehouse":row.warehouse
# 			})
# 			if not existing_stock:
# 				frappe.throw(f"At {row.idx} item : {row.item} is not Avaliable")
			