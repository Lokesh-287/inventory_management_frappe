# Copyright (c) 2026, Lokesh and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Sales(Document):
    def validate(self):
        self.validate_items()
    def before_submit(self):
        self.validate_items()
        # self.check_bank_account()
    def on_submit(self):
        self.update_stock()
    def on_cancel(self):
        pass
    def update_stock(self):
        for row in self.items:
            bin_name=frappe.db.get_value("Bin",{
				"warehouse":row.warehouse,
				"item":row.item,
				"company_name":self.company_name
			},"name")
            if not bin_name:
                frappe.throw(f"Bin not found for {row.item} in {row.warehouse}")
            bin=frappe.get_doc("Bin",bin_name)
            if bin.qty<row.qty:
                frappe.throw(
                    f"Insufficient stock for {row.item}. Available: {bin.qty}"
                )
            bin.qty-=row.qty
            bin.save()
            stock_log=frappe.get_doc({
			"doctype":"Stock Ledger",
			"item":row.item,
			"warehouse":row.warehouse,
			"qty":-row.qty,
			"company":self.company_name,
			"voucher_id":self.name,
            "voucher_type":"Sales"
		    })
            stock_log.insert()
    # def check_bank_account(self):

    #     company_bank = frappe.db.exists(
    #     "Bank Account",
    #     {
    #         "account_type": "Company",
    #         "account_holder": self.company_name
    #     })
    #     if not company_bank:
    #         frappe.throw(
    #         f"{self.company_name} does not have a Bank Account configured"
    #         )
        

    def validate_items(self):
        total=0
        for row in self.items:
            
            if not row.item:
                frappe.throw(f"In row {row.idx} select a Item ")
            if row.qty <=0:
                frappe.throw(f"In row {row.idx} qty is not valide")
            if not row.warehouse:
                frappe.throw(f"In row {row.idx} Select a warehouse")
            warehouse_company=frappe.get_value("Warehouse",row.warehouse,"company")
            if warehouse_company !=self.company_name :
                frappe.throw(f"In row {row.idx} This Warehouse {row.warehouse} is not avaliable for this company ( {self.company_name})")
            qty=frappe.get_value("Bin",{
                "item":row.item,
                "company_name":self.company_name,
                "warehouse":row.warehouse
            },"qty")#if it has no value it return None so we using that Here i am avoiding exist function 
            if  qty is None:
                frappe.throw(f"In row {row.idx} {row.item} is not available in {self.company_name} and {row.warehouse}")
            if  qty<=0:
                frappe.throw(f"In row {row.idx} {row.item} is out of stock in {row.warehouse}")
            if(row.qty > qty):
                frappe.throw(f"In row {row.idx} {row.item} is only avaliable {qty}")
            total+=row.amount
        self.total=total 
