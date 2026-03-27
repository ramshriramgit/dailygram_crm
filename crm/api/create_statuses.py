import frappe

def run():
    new_statuses = ['Started', 'Early Review', 'Strong Contender', 'Jury Ready', 'Under Review', 'Shortlisted', 'Confirmed', 'Lost']
    for s in new_statuses:
        if not frappe.db.exists('CRM Lead Status', s):
            try:
                frappe.get_doc({'doctype': 'CRM Lead Status', 'status': s}).insert(ignore_permissions=True)
            except Exception as e:
                print(f"Failed to create {s}: {e}")
    frappe.db.commit()
    print("Statuses successfully created!")
