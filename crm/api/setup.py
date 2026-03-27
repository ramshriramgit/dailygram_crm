import frappe

# Setup module for CRM app

def add_sync_field():
    from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
    create_custom_fields({'FCRM Settings': [{'fieldname': 'last_razorpay_sync', 'label': 'Last Razorpay Sync', 'fieldtype': 'Datetime', 'insert_after': 'dropdown_items'}]})
    frappe.db.commit()
    frappe.db.set_value('FCRM Settings', None, 'last_razorpay_sync', frappe.utils.now_datetime())
    frappe.db.commit()
    print("Added last_razorpay_sync to FCRM Settings.")
