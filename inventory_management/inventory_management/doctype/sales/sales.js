// Copyright (c) 2026, Lokesh and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales", {
	refresh(frm) {
	},
    supplier:function(frm){
        frm.set_query("item","items",function(doc){
            return{
                filters:{
                    supplier:doc.supplier
                }
            }
        })
    }
});

frappe.ui.form.on("Sales Item",{
    item:function(frm,cdt,cdn){
        let row=locals[cdt][cdn]
        if(!row.warehouse && frm.doc.warehouse){
            frappe.model.set_value(cdt,cdn,"warehouse",frm.doc.warehouse)
        }
    },
    qty:function(frm,cdt,cdn){
        let row=locals[cdt][cdn]
        frappe.model.set_value(cdt,cdn,"amount",row.rate*row.qty)
    }
})
