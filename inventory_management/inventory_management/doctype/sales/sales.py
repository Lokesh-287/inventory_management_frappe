# Copyright (c) 2026, Lokesh and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Sales(Document):
    pass
# 	def validate(self):
# 		for row in self.items:
# 			if not row.qty:
# 				frappe.throw(f"for row {row.idx} enter the Quantity")
# 			if not row.warehouse :
# 				if self.warehouse:
# 					row.warehouse=self.warehouse
# 				else:
# 					frappe.throw(f"u does not select the warehouse in default and also not in row {row.idx}")
	
# 	def on_submit(self):
# 		bank_account=frappe.db.get_value("Bank Account",
# 								   {
# 									   "account_holder":self.company,
# 								   },
# 								   "name"
# 								   )
# 		if not bank_account:
# 			frappe.throw(f"{self.company} has no Bank Account. Please create it first.")
# 		bank_account_doc=frappe.get_doc("Bank Account",bank_account)
# 		total_amount=sum(row.amount for row in self.items)
# 		for row in self.items:
# 			self.update_stock(row)
# 		bank_account_doc.bank_balance+=total_amount
# 		bank_account_doc.save()
	
# 	def update_stock(self,row):
# 		existing_stock= frappe.db.exists("Bin",
# 								   {
# 									   "warehouse":row.warehouse,
# 									   "item":row.item,
# 									   "company_name":self.company
# 								   })
# 		if not existing_stock:
# 			frappe.throw(f"{self.item} is not Avaliable in {self.warehouse},{self.company}")
		
		
