// Copyright (c) 2026, Lokesh and contributors
// For license information, please see license.txt

frappe.ui.form.on("Sales", {
	refresh(frm) {
        frm.set_query("warehouse",()=>{
            return{
                filters:{
                    company:frm.doc.company_name
                }
            }
        })
        if(!frm.is_new() && frm.doc.docstatus ===0){
            frm.add_custom_button("Make Payment",()=>{
                get_bank_account("Company",frm.doc.company_name).then(com_acc=>{
                    get_bank_account("Customer",frm.doc.customer).then(cus_acc=>{
                        if(!com_acc || !cus_acc){
                        frappe.throw(frm.doc.company_name+" has no bankaccount ")
                    }
                    frappe.new_doc("Payment",{
                        voucher:"Sales",
                        voucher_id:frm.doc.name,
                        company_name:frm.doc.company_name,
                        total_debit:frm.doc.total,
                        total_credit:0,
                        payment_items:[
                        {
                            type:"Debit",
                            account:com_acc,
                            credit:0,
                            debit:frm.doc.total
                        },{
                            type:"Credit",
                            account:cus_acc,
                            credit:frm.doc.total,
                            debit:0
                        }
                        ]
                    })
                    })
                })
            })
        }
	},
    warehouse(frm){
        if(!frm.doc.items || !frm.doc.items.length) return
        frm.doc.items.forEach(row=>{
            if(!row.warehouse){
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

frappe.ui.form.on("Sales Item",{
    item:function(frm,cdt,cdn){

        let row=locals[cdt][cdn]
        if(!row || !row.item)return
        if(!frm.doc.company_name){
            frappe.msgprint("Select company before Selecting items ")
            frappe.model.set_value(cdt, cdn, "item", "");
            frappe.model.set_value(cdt, cdn, "warehouse", "");
            frappe.model.set_value(cdt, cdn, "rate", 0);
            frappe.model.set_value(cdt, cdn, "amount", 0);
            return
        }
        frappe.call({
            method:"inventory_management.Utility.get_default_warehouse.get_default_warehouse",
                args:{
                    item:row.item,
                    company:frm.doc.company_name
                },
                callback:function(r){
                    if(r.message){
                        console.log(r.message)
                        frappe.model.set_value(cdt, cdn, "warehouse", r.message);
                    }else if(frm.doc.warehouse){
                        frappe.model.set_value(cdt, cdn, "warehouse", frm.doc.warehouse);
                    }else{
                        frappe.msgprint(
                            "No Default warehouse found for "+row.item)
                        frappe.model.set_value(cdt, cdn, "warehouse", "");
                        
                    }
                }
            })
            if(row.rate && row.qty)
        frappe.model.set_value(cdt,cdn,"amount",row.rate*row.qty)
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
    if(row.item && row.qty && row.rate){
    frappe.model.set_value(cdt,cdn,"amount",row.qty*row.rate)
    }else{
    frappe.model.set_value(cdt,cdn,"amount",0)
    }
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