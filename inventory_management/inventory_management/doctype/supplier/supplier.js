// Copyright (c) 2026, Lokesh and contributors
// For license information, please see license.txt

frappe.ui.form.on("Supplier", {
	refresh(frm) {
        if(!frm.is_new()){
            frm.add_custom_button("Add BankAccount",()=>{
                frappe.new_doc("Bank Account",{
                    account_type:"Supplier",
                    account_holder:frm.doc.name
                })
            })
        }
	},
});
