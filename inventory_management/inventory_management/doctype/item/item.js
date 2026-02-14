// Copyright (c) 2026, Lokesh and contributors
// For license information, please see license.txt

frappe.ui.form.on("Item", {
	setup(frm) {
        frm.set_query("warehouse","default_warehouse",(doc,cdt,cdn)=>{
            let row=locals[cdt][cdn]
            return{
                filters:{
                    company:row.company
                }
            }
        })
	},
});

frappe.ui.form.on("default_warehouse", {
	
});



