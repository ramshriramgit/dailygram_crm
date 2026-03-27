import frappe
import json
from frappe.utils import random_string
from crm.api.razorpay_api import create_razorpay_payment_link, _get_razorpay_client

def resolve_lead(token=None, lead_id=None):
	if lead_id and frappe.db.exists("CRM Lead", lead_id):
		return lead_id
	if token:
		name = frappe.db.get_value("CRM Lead", {"guest_token": token}, "name")
		if name: return name
	frappe.throw("Invalid or Expired Tracking Session")

def _get_manager_details(lead):
	if isinstance(lead, str):
		lead = frappe.get_doc("CRM Lead", lead)
	
	manager_id = lead.get("lead_owner")
	if manager_id in ["Administrator", "Guest"]:
		manager_id = None
	
	# Fallback to assigned users if no owner is set
	if not manager_id:
		assigned_users = [u for u in lead.get_assigned_users() if u not in ["Administrator", "Guest"]]
		if assigned_users:
			manager_id = assigned_users[0]
			
	if manager_id:
		user = frappe.get_cached_doc("User", manager_id)
		
		# Clean phone number for WhatsApp URL (digits only)
		raw_phone = user.mobile_no or user.phone or ""
		clean_phone = "".join(filter(str.isdigit, raw_phone))
		
		return {
			"name": user.full_name,
			"image": user.user_image,
			"phone": clean_phone
		}
	
	# Fallback to a default support manager
	return {
		"name": "Ananya Patel",
		"image": "/assets/crm/images/manager_fallback.jpg",
		"phone": "919876543210"
	}

@frappe.whitelist(allow_guest=True)
def get_event_details(event_id):
	if not event_id or not frappe.db.exists("CRM Award Event", event_id):
		return {"status": "error", "message": "Invalid Event ID"}
	
	event = frappe.get_doc("CRM Award Event", event_id)
	return {
		"status": "success",
		"event_name": event.event_name,
		"nomination_fees": float(event.nomination_fees or 0),
		"entry_pass_fees": float(event.entry_pass_fees or 0),
		"event_logo": event.event_logo
	}

@frappe.whitelist(allow_guest=True)
def initialize_soft_lead(data, token=None, lead_id=None):
	"""Step 1: Save standard lead early to prevent abandoment issues"""
	if isinstance(data, str): data = json.loads(data)
	if not data.get('client_name') or not data.get('email'):
		frappe.throw("Name and Email are required.")

	existing_lead_id = None
	try:
		if token or lead_id:
			existing_lead_id = resolve_lead(token, lead_id)
	except Exception:
		pass

	if existing_lead_id:
		doc = frappe.get_doc("CRM Lead", existing_lead_id)
		guest_token = doc.guest_token
	else:
		doc = frappe.new_doc("CRM Lead")
		guest_token = random_string(32)
		doc.guest_token = guest_token

	doc.salutation = data.get("salutation")
	doc.first_name = data.get("first_name")
	doc.last_name = data.get("last_name")

	doc.email = data.get('email')
	doc.mobile_number = data.get('mobile_number')
	doc.organization = data.get('brand_name')
	doc.website = data.get('company_website')
	doc.territory = data.get('state')
	doc.award_category = data.get('award_category')
	doc.district = data.get('district')
	doc.event = data.get('event')

	if existing_lead_id:
		doc.save(ignore_permissions=True)
	else:
		doc.status = "Started"
		doc.drop_off_step = "Eligibility Review Completed"
		doc.profile_completion_percent = 20
		doc.insert(ignore_permissions=True)
	
	return {
		"status": "success", 
		"guest_token": guest_token, 
		"lead_id": doc.name,
		"manager_details": _get_manager_details(doc)
	}

@frappe.whitelist(allow_guest=True)
def autosave_nomination(token=None, lead_id=None, data=None):
	"""Debounced endpoint to sync states over Phase 2-5 seamlessly"""
	if not token and not lead_id: return {"status": "error"}
	if isinstance(data, str): data = json.loads(data)

	resolved_id = resolve_lead(token, lead_id)
	lead = frappe.get_doc("CRM Lead", resolved_id)
	
	allowed_fields = [
		"identity_leader_in", "identity_work_in", "drop_off_step", "status", 
		"profile_completion_percent", "gst_number", "company_type", 
		"website", "no_of_employees", "incrporation_date", "organization",
		"instagram_brand", "instagram_awardee", "company_name", "brand_name",
		"salutation", "first_name", "last_name", "district", "territory", "award_category",
		"nominee_photo", "nominee_brand_logo"
	]

	for fieldname, value in data.items():
		if fieldname in allowed_fields:
			lead.set(fieldname, value)
	
	lead.save(ignore_permissions=True)
	return {"status": "success", "lead_status": lead.get("status")}

@frappe.whitelist(allow_guest=True)
def get_lead_state(token=None, lead_id=None):
	resolved_id = resolve_lead(token, lead_id)
	lead = frappe.get_doc("CRM Lead", resolved_id)
	
	event_details = {}
	if lead.event:
		event = frappe.get_doc("CRM Award Event", lead.event)
		event_details = {
			"event_name": event.event_name,
			"nomination_fees": float(event.nomination_fees or 0),
			"entry_pass_fees": float(event.entry_pass_fees or 0),
			"event_logo": event.event_logo
		}

	return {
		"status": "success",
		"lead_id": lead.name,
		"guest_token": lead.guest_token,
		"lead_status": lead.get("status"),
		"client_name": f"{lead.first_name or ''} {lead.last_name or ''}".strip(),
		"salutation": lead.salutation,
		"first_name": lead.first_name,
		"last_name": lead.last_name,
		"district": lead.district,
		"state": lead.state,
		"email": lead.email,
		"mobile_number": lead.mobile_number,
		"identity_leader_in": lead.identity_leader_in,
		"identity_work_in": lead.identity_work_in,
		"award_category": lead.award_category,
		"gst_number": lead.gst_number,
		"company_type": lead.company_type,
		"company_website": lead.company_website,
		"no_of_employees": lead.no_of_employees,
		"incrporation_date": lead.incrporation_date,
		"instagram_brand": lead.instagram_brand,
		"instagram_awardee": lead.instagram_awardee,
		"nominee_photo": lead.nominee_photo,
		"nominee_brand_logo": lead.nominee_brand_logo,
		"brand_name": lead.organization,
		"company_website": lead.website,
		"state": lead.territory,
		"legal_name": lead.company_name,
		"company_name": lead.company_name,
		"event": lead.event,
		"manager_details": _get_manager_details(lead),
		"event_details": event_details
	}

@frappe.whitelist(allow_guest=True)
def create_nomination_order(token=None, lead_id=None, extra_passes=0):
	resolved_id = resolve_lead(token, lead_id)
	extra_passes = int(extra_passes or 0)
	doc = frappe.get_doc("CRM Lead", resolved_id)

	if doc.get("status") != "Shortlisted":
		frappe.throw("Nomination has not been shortlisted for payment yet.")

	event_id = doc.event
	if not event_id or not frappe.db.exists("CRM Award Event", event_id):
		frappe.throw("Missing Campaign Event ID. Connect with your sales rep.")
		
	event = frappe.get_doc("CRM Award Event", event_id)
	nomination_fees = float(event.nomination_fees or 0)
	entry_pass_fees = float(event.entry_pass_fees or 0)

	amount = nomination_fees + (extra_passes * entry_pass_fees)

	for i in range(len(doc.products) - 1, -1, -1):
		del doc.products[i]

	doc.append("products", {
		"product_name": f"Nomination Fee ({event.event_name}) - Includes 2 Passes",
		"qty": 1,
		"rate": nomination_fees,
		"amount": nomination_fees
	})
	if extra_passes > 0:
		doc.append("products", {
			"product_name": "Extra Entry Passes",
			"qty": extra_passes,
			"rate": entry_pass_fees,
			"amount": extra_passes * entry_pass_fees
		})
	doc.save(ignore_permissions=True)

	client = _get_razorpay_client()
	txn = frappe.get_doc({
		"doctype": "CRM Razorpay Transaction",
		"amount": amount,
		"payment_status": "Pending",
		"reference_doctype": "CRM Lead",
		"reference_docname": doc.name
	}).insert(ignore_permissions=True)

	order_data = {
		"amount": int(amount * 100),
		"currency": "INR",
		"receipt": txn.name,
		"payment_capture": 1
	}

	try:
		order = client.order.create(data=order_data)
		txn.razorpay_order_id = order.get("id")
		txn.save(ignore_permissions=True)
		frappe.db.commit()

		return {
			"status": "success",
			"order_id": order.get("id"),
			"transaction_id": txn.name,
			"key_id": frappe.conf.get("razorpay_key"),
			"lead_id": doc.name,
			"amount": amount * 100
		}
	except Exception as e:
		frappe.throw(f"Failed to initialize payment gateway: {str(e)}")

@frappe.whitelist(allow_guest=True)
def verify_nomination_payment(razorpay_payment_id, razorpay_order_id, razorpay_signature, transaction_id, lead_id):
	client = _get_razorpay_client()
	params = {
		"razorpay_order_id": razorpay_order_id,
		"razorpay_payment_id": razorpay_payment_id,
		"razorpay_signature": razorpay_signature,
	}

	try:
		client.utility.verify_payment_signature(params)
	except Exception as e:
		frappe.throw("Signature authentication failed!")

	try:
		payment_info = client.payment.fetch(razorpay_payment_id)
		amount_paid = payment_info["amount"] / 100.0
	except Exception as e:
		frappe.throw("Payment fetch failed!")

	if frappe.db.exists("CRM Razorpay Transaction", transaction_id):
		txn = frappe.get_doc("CRM Razorpay Transaction", transaction_id)
		txn.payment_status = "Completed"
		txn.razorpay_payment_id = razorpay_payment_id
		txn.razorpay_signature = razorpay_signature
		txn.payment_date = frappe.utils.now_datetime()
		txn.save(ignore_permissions=True)

		lead = frappe.get_doc("CRM Lead", lead_id)
		lead.append("payments", {
			"amount": amount_paid,
			"payment_status": "Completed",
			"razorpay_order_id": razorpay_order_id,
			"razorpay_payment_id": razorpay_payment_id,
			"razorpay_signature": razorpay_signature,
			"payment_date": frappe.utils.now_datetime(),
			"transaction": txn.name,
		})
		lead.total_paid = (lead.get("total_paid") or 0.0) + amount_paid
		lead.payment_status = "Completed"
		
		lead.status = "Confirmed"
		lead.drop_off_step = "Payment Secured"
		lead.profile_completion_percent = 100
		
		lead.save(ignore_permissions=True)
		frappe.db.commit()

		return {"status": "success"}
	else:
		frappe.throw("Transaction ID map failed.")

@frappe.whitelist(allow_guest=True)
def upload_file(token=None, lead_id=None, file_data=None, filename=None, fieldname=None):
	import base64
	from frappe.utils.file_manager import save_file
	
	frappe.logger().debug(f"CRM Nomination: Uploading {fieldname} for Lead {lead_id} (Token: {token})")
	
	if not file_data or not fieldname: 
		frappe.logger().error("CRM Nomination: Invalid payload for upload")
		frappe.throw("Invalid payload")
		
	resolved_id = resolve_lead(token, lead_id)
	frappe.logger().debug(f"CRM Nomination: Resolved Lead ID: {resolved_id}")
	
	if fieldname not in ["nominee_photo", "nominee_brand_logo"]:
		frappe.logger().error(f"CRM Nomination: Invalid field for upload: {fieldname}")
		frappe.throw("Invalid field for upload")

	if "," in file_data:
		file_data = file_data.split(",")[1]
		
	decoded = base64.b64decode(file_data)
	f = save_file(filename, decoded, "CRM Lead", resolved_id, is_private=0, df=fieldname)
	
	if not f:
		frappe.logger().error(f"CRM Nomination: save_file returned None for {fieldname}")
		frappe.throw("Failed to save file")
		
	frappe.db.set_value("CRM Lead", resolved_id, fieldname, f.file_url)
	frappe.db.commit()
	
	frappe.logger().debug(f"CRM Nomination: File saved successfully: {f.file_url}")
	return {"status": "success", "file_url": f.file_url}

@frappe.whitelist()
def seed_territories():
	"""Helper to populate Territory doctype with Indian States for mapping"""
	states = [
		"Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", 
		"Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", 
		"Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", 
		"Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", 
		"Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", 
		"Lakshadweep", "Puducherry"
	]
	added = 0
	for state in states:
		if not frappe.db.exists("CRM Territory", state):
			frappe.get_doc({
				"doctype": "CRM Territory",
				"territory_name": state
			}).insert(ignore_permissions=True)
			added += 1
	
	frappe.db.commit()
	return f"Added {added} territories."
