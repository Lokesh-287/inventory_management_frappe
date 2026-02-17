frappe.ui.form.on("Purchase", {
	refresh(frm) {
        if(!frm.is_new() && frm.doc.docstatus===0)
        frm.add_custom_button("Make Payment",()=>{
            get_bank_account("Company",frm.doc.company).then(com_acc=>{
                    get_bank_account("Supplier",frm.doc.supplier).then(sup_acc=>{
                        if(!com_acc || !sup_acc)
                        {
                            frappe.throw("Bank Account not found");
                        }
                        frappe.new_doc("Payment",{
                            voucher:"Purchase",
                            voucher_no:frm.doc.name,
                            company_name:frm.doc.company,
                            voucher_id:frm.doc.name,
                            total_debit:0,
                            total_credit:frm.doc.total,
                            payment_items:[
                                {
                                    type:"Debit",
                                    account:sup_acc,
                                    credit:0,
                                    debit:frm.doc.total
                                },
                                {
                                    type:"Credit",
                                    account:com_acc,
                                    credit:frm.doc.total,
                                    debit:0
                                }
                            ]
                        })
                    })
            })
        })
	},
    supplier:function(frm){
        frm.set_query("item","items",(doc,cdt,cdn)=>{
            return{
                filters:{
                    supplier:doc.supplier
                }
            }   
        })
    },
    warehouse:function(frm){
        frm.doc.items.forEach(row=>{
            if(!row.warehouse)
            {
                frappe.model.set_value(
                    row.doctype,
                    row.name,
                    "warehouse",
                    frm.doc.warehouse
                )
            }
        })
    }
});
frappe.ui.form.on("Purchase Item",{
    item:function(frm,cdt,cdn){
        let row = locals[cdt][cdn]
        if(row.item && frm.doc.company){
        frappe.call({
            method:"inventory_management.Utility.get_default_warehouse.get_default_warehouse",
            args:{
                item:row.item,
                company:frm.doc.company
            },
        callback:function(r){
            if(r.message){
                frappe.model.set_value(cdt,cdn,"warehouse",r.message)
            }
            else if(frm.doc.warehouse){
                frappe.model.set_value(cdt,cdn,"warehouse",frm.doc.warehouse)
            }
        }
        })
        frappe.model.set_value(cdt,cdn,"qty",1)
    }else{
        frappe.throw("Select Company Before ")
    }
    },
    qty:function(frm,cdt,cdn){
        let row=locals[cdt][cdn]
        set_amount(row,cdt,cdn)
    },
    rate:function(fmr,cdt,cdn){
        let row=locals[cdt][cdn]
        set_amount(row,cdt,cdn)
    }
})
function set_amount(row,cdt,cdn){
    if(row.item && row.qty && row.rate)
    frappe.model.set_value(cdt,cdn,"amount",row.qty*row.rate)
}

function get_bank_account(a_t,a_h){//a_t=account_type,a_h= account_holder
    return frappe.db.get_value("Bank Account",{
                            account_type:a_t,
                            account_holder:a_h
                        },"name").then(r=>{
                            if(r.message){
                                return r.message.name
                            }
                        })
}