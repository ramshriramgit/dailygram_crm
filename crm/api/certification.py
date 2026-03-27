import frappe
from crm.api.public_nomination import resolve_lead
from frappe.utils.pdf import get_pdf

@frappe.whitelist(allow_guest=True)
def view_recognition_certificate(token=None, lead_id=None):
	try:
		lead_name = resolve_lead(token, lead_id)
		lead = frappe.get_doc("CRM Lead", lead_name)
		
		# Log intent for sales tracking
		frappe.db.set_value("CRM Lead", lead_name, {
			"certificate_downloaded": 1,
			"last_certificate_download_on": frappe.utils.now_datetime()
		}, update_modified=False)
		frappe.db.commit()

		context = {
			"doc": lead,
			"full_name": lead.certificate_name or lead.client_name or f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
			"date": frappe.utils.formatdate(frappe.utils.nowdate(), "dd MMM, yyyy"),
			"download_link": f"/api/method/crm.api.certification.download_recognition_certificate?token={token or ''}&lead_id={lead_id or ''}"
		}
		
		html = frappe.render_template("crm/fcrm/doctype/crm_lead/templates/recognition_certificate.html", context)
		frappe.response.type = "download"
		frappe.response.display_content_as = "inline"
		frappe.response.filecontent = html
		frappe.response.content_type = "text/html"
		frappe.response.filename = "certificate.html"
		
	except Exception as e:
		html = f"<h2>Access Denied</h2><p>Invalid or expired certificate link. Ref: {str(e)}</p>"
		frappe.response.type = "download"
		frappe.response.display_content_as = "inline"
		frappe.response.filecontent = html
		frappe.response.content_type = "text/html"
		frappe.response.filename = "error.html"

@frappe.whitelist(allow_guest=True)
def download_recognition_certificate(token=None, lead_id=None):
	try:
		lead_name = resolve_lead(token, lead_id)
		lead = frappe.get_doc("CRM Lead", lead_name)
		
		context = {
			"doc": lead,
			"full_name": lead.certificate_name or lead.client_name or f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
			"date": frappe.utils.formatdate(frappe.utils.nowdate(), "dd MMM, yyyy"),
			"is_pdf": True
		}
		
		html = frappe.render_template("crm/fcrm/doctype/crm_lead/templates/recognition_certificate.html", context)
		pdf_content = get_pdf(html, {"orientation": "Landscape", "page-size": "A4"})
		
		frappe.response.type = "download"
		frappe.response.filecontent = pdf_content
		frappe.response.content_type = "application/pdf"
		frappe.response.filename = f"Certificate_{lead.first_name}.pdf"
		
	except Exception as e:
		frappe.throw(str(e))


@frappe.whitelist(allow_guest=True)
def view_award_invitation(token=None, lead_id=None):
	try:
		lead_name = resolve_lead(token, lead_id)
		lead = frappe.get_doc("CRM Lead", lead_name)
		
		if lead.status != "Confirmed":
			html = "<h2>Access Restricted</h2><p>Official invitations are reserved for confirmed participants only.</p>"
			frappe.response.type = "download"
			frappe.response.display_content_as = "inline"
			frappe.response.filecontent = html
			frappe.response.content_type = "text/html"
			frappe.response.filename = "restricted.html"
			return

		context = {
			"doc": lead,
			"full_name": f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
			"event_date": "25 April 2025"
		}
		
		html = frappe.render_template("crm/fcrm/doctype/crm_lead/templates/award_invitation.html", context)
		pdf_content = get_pdf(html, {"orientation": "Portrait", "page-size": "A5"})
		
		frappe.response.type = "download"
		frappe.response.filecontent = pdf_content
		frappe.response.content_type = "application/pdf"
		frappe.response.filename = f"Official_Invitation_{lead.first_name}.pdf"
		
	except Exception as e:
		html = f"<h2>Access Denied</h2><p>Invalid or expired invitation link. Ref: {str(e)}</p>"
		frappe.response.type = "download"
		frappe.response.display_content_as = "inline"
		frappe.response.filecontent = html
		frappe.response.content_type = "text/html"
		frappe.response.filename = "error.html"

