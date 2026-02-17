# Copyright (c) 2026, Lokesh and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Payment(Document):
	def validate(self):
		if(not self.voucher):
			frappe.throw("select the voucher to process payment")
		if(self.voucher !="Investment"):
			for row in self.payment_items:
				if not row.account and (row.type=="Credit" or row.type=="Debit"):
					frappe.throw(f"There should be a account in row {row.idx} for {self.voucher}")

		
	def before_submit(self):
		if not self.voucher_id and (self.voucher == "Purchase" or self.voucher == "Sales"):
			frappe.throw("You cant make payment without voucher id..!")
		if self.voucher == "Purchase" :
			for row in self.payment_items:
				if(row.type == "Credit"):
					bank_balance=frappe.db.get_value("Bank Account",row.account,"bank_balance")
					if bank_balance < self.total_credit:
						frappe.throw("Company Have insufficient balance")
		elif self.voucher =="Sales":
			for row in self.payment_items:
				if(row.type == "Credit"):
					bank_balance=frappe.db.get_value("Bank Account",row.account,"bank_balance")
					if bank_balance < self.total_credit:
						frappe.throw("Customer Have Insufficient balance")

	def on_submit(self):
		if(self.voucher=="Investment"):
			self.make_payment()
		elif(self.voucher == "Purchase" and self.voucher_id):#if purchase to submit that document using this v_id to submit 
			self.make_payment()
			frappe.get_doc("Purchase",self.voucher_id).submit()
		elif(self.voucher == "Sales" and self.voucher_id ):
			self.make_payment()
			doc=frappe.db.get_value("Sales",self.voucher_id,"docstatus")
			print(doc,"!!!!!!!!!!!!!!!!!")
			frappe.get_doc("Sales",self.voucher_id).submit()

		

	def make_payment(self):# this will update the Bank_balance 
		if self.voucher == "Investment":
			for row in self.payment_items:
				if(row.type=="Debit"):
					print(f"{row.account} {row.debit}")
					bank_account=frappe.get_doc("Bank Account",row.account)
					bank_account.bank_balance+=(row.debit or 0)
					bank_account.save()
		elif self.voucher=="Purchase":
			for row in self.payment_items:
				if row.type=="Credit":
					bank_account=frappe.get_doc("Bank Account",row.account)
					bank_account.bank_balance-=(row.credit or 0)
					bank_account.save()
		elif self.voucher=="Sales":
			for row in self.payment_items:
				bank_account=frappe.get_doc("Bank Account",row.account)
				if row.type=="Credit":
					bank_account.bank_balance-=(row.credit or 0)
				if row.type=="Debit":
					bank_account.bank_balance+=(row.debit or 0)
				bank_account.save()
				
			
	def on_cancel(self):
			for row in self.payment_items:

				bank_account=frappe.get_doc("Bank Account",row.account)
				if self.voucher == "Investment":
					if row.type=="Debit":
						bank_account.bank_balance-=(row.debit or 0)
				elif self.voucher == "Purchase":
					if row.type=="Credit":
						bank_account.bank_balance += (row.credit or 0)
				elif self.voucher == "Sales":
					if row.type == "Debit":
						bank_account.bank_balance -= (row.debit or 0)
					if row.type == "Credit":
						bank_account.bank_balance += (row.credit or 0)


				bank_account.save()
		#Cancel linked voucher document
			if self.voucher in ["Purchase", "Sales"] and self.voucher_id:
				linked_doc = frappe.get_doc(self.voucher, self.voucher_id)
				if linked_doc.docstatus == 1:
					linked_doc.cancel()