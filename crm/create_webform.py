import frappe

def create_form():
    if frappe.db.exists("Web Form", "self-nomination"):
        frappe.delete_doc("Web Form", "self-nomination")
    
    doc = frappe.new_doc("Web Form")
    doc.title = "Self Nomination"
    doc.route = "self-nomination"
    doc.doc_type = "CRM Lead"
    doc.module = "FCRM"
    doc.is_standard = 1
    doc.published = 1
    doc.login_required = 0
    doc.allow_incomplete = 0
    doc.show_as_grid = 0
    
    fields = [
        {"fieldname": "client_name", "fieldtype": "Data", "label": "Client Name", "reqd": 1, "hidden": 0},
        {"fieldname": "email", "fieldtype": "Data", "label": "Email", "reqd": 1, "hidden": 0},
        {"fieldname": "mobile_number", "fieldtype": "Data", "label": "Mobile Number", "reqd": 1, "hidden": 0},
        {"fieldname": "whatsapp_number", "fieldtype": "Data", "label": "WhatsApp Number", "hidden": 0},
        {"fieldname": "gender", "fieldtype": "Link", "options": "Gender", "label": "Gender", "hidden": 0},
        {"fieldname": "date_of_birth", "fieldtype": "Date", "label": "Date of Birth", "hidden": 0},
        
        {"fieldname": "page_break_2", "fieldtype": "Page Break", "hidden": 0},
        {"fieldname": "company_name", "fieldtype": "Data", "label": "Company Name", "hidden": 0},
        {"fieldname": "company_website", "fieldtype": "Data", "label": "Company Website", "hidden": 0},
        {"fieldname": "company_type", "fieldtype": "Select", "label": "Company Type", "options": "\nPrivate Limited\nLimited\nNGO\nSole Proprietor\nUnregistered\nGovt / PSU", "hidden": 0},
        {"fieldname": "incrporation_date", "fieldtype": "Date", "label": "Company Incorporation Date", "hidden": 0},
        
        {"fieldname": "page_break_3", "fieldtype": "Page Break", "hidden": 0},
        {"fieldname": "address", "fieldtype": "Small Text", "label": "Address", "hidden": 0},
        {"fieldname": "state", "fieldtype": "Data", "label": "State", "hidden": 0},
        {"fieldname": "district", "fieldtype": "Data", "label": "District", "hidden": 0},
        {"fieldname": "gst_number", "fieldtype": "Data", "label": "GST Number", "hidden": 0},
        {"fieldname": "pan_number", "fieldtype": "Data", "label": "PAN Number", "hidden": 0},
        
        {"fieldname": "page_break_4", "fieldtype": "Page Break", "hidden": 0},
        {"fieldname": "nomination_type", "fieldtype": "Select", "label": "Nomination Type", "options": "\nIndividual\nCompany", "reqd": 1, "hidden": 0},
        {"fieldname": "event", "fieldtype": "Link", "label": "Event", "options": "CRM Award Event", "reqd": 1, "hidden": 0},
        {"fieldname": "products", "fieldtype": "Table", "label": "Products", "options": "CRM Products", "hidden": 0},
        {"fieldname": "total_payable_html", "fieldtype": "HTML", "label": "Total Payable", "options": "<div id='total-payable-container' style='padding: 15px; background: #f8f9fa; border-radius: 8px; margin-top: 20px;'><h3 style='margin: 0;'>Total Payable: ₹<span id='total-payable-amt'>0.00</span></h3></div>", "hidden": 0}
    ]
    
    for f in fields:
        doc.append("web_form_fields", f)
        
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    print("Created Web Form!")
