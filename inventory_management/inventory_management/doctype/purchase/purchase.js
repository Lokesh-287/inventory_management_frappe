frappe.ui.form.on("Purchase", {
	refresh(frm) {
	},
    supplier:function(frm){
        frm.set_query("item","items",(doc,cdt,cdn)=>{
            return{
                filters:{
                    supplier:doc.supplier
                }
            }
        })
    }
});
frappe.ui.form.on("Purchase Item",{
    item:function(frm,cdt,cdn){
        let row=locals[cdt][cdn]
        if (!row.warehouse && frm.doc.warehouse){
            // frappe.model.set_value(cdt,cdn,"warehouse",frm.doc.warehouse)
            frappe.model.set_value(cdt,cdn,"warehouse",frm.doc.warehouse)
        }
    },
    qty:function(frm,cdt,cdn){
        let row=locals[cdt][cdn]
        frappe.model.set_value(cdt,cdn,"amount",row.qty*row.rate)
    }
})
