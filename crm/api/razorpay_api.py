import frappe
import razorpay
from frappe import _


@frappe.whitelist()
def get_razorpay_order(doctype, docname, amount=None):
	doc = frappe.get_doc(doctype, docname)

	# If partial amount not specified, derive remaining balance
	if not amount:
		if not doc.get("award_event"):
			frappe.throw(_("No Award Event linked to this {0}").format(_(doctype)))

		nomination_fee = 0
		if doc.get("award_event"):
			award_event = frappe.get_doc("CRM Award Event", doc.award_event)
			nomination_fee = award_event.get("nomination_fee") or 0

		if not nomination_fee:
			frappe.throw(_("Nomination fee is not set on the Award Event"))

		amount = nomination_fee - (doc.get("total_paid") or 0)

	amount = float(amount)
	if amount <= 0:
		frappe.throw(_("Nothing left to pay. The full amount has already been collected."))

	client = _get_razorpay_client()

	order_data = {
		"amount": int(amount * 100),  # Razorpay expects paise
		"currency": "INR",
		"receipt": docname,
		"payment_capture": 1,
	}

	try:
		order = client.order.create(data=order_data)
		return order
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), _("Razorpay Order Creation Failed"))
		frappe.throw(_("Could not create Razorpay order: {0}").format(str(e)))


@frappe.whitelist()
def verify_razorpay_payment(
	doctype, docname, razorpay_order_id, razorpay_payment_id, razorpay_signature
):
	client = _get_razorpay_client()

	params = {
		"razorpay_order_id": razorpay_order_id,
		"razorpay_payment_id": razorpay_payment_id,
		"razorpay_signature": razorpay_signature,
	}

	try:
		client.utility.verify_payment_signature(params)
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), _("Razorpay Signature Verification Failed"))
		frappe.throw(_("Payment signature verification failed: {0}").format(str(e)))

	# Fetch actual amount paid from Razorpay
	try:
		payment_info = client.payment.fetch(razorpay_payment_id)
		amount_paid = payment_info["amount"] / 100.0
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), _("Razorpay Payment Fetch Failed"))
		frappe.throw(_("Could not fetch payment details: {0}").format(str(e)))

	now = frappe.utils.now_datetime()

	# 1. Create the standalone CRM Razorpay Transaction (source of truth)
	txn = frappe.get_doc({
		"doctype": "CRM Razorpay Transaction",
		"reference_doctype": doctype,
		"reference_docname": docname,
		"amount": amount_paid,
		"payment_status": "Completed",
		"razorpay_order_id": razorpay_order_id,
		"razorpay_payment_id": razorpay_payment_id,
		"razorpay_signature": razorpay_signature,
		"payment_date": now,
	})
	txn.insert(ignore_permissions=True)

	# 2. Add linked row to the parent Lead/Deal child table
	parent = frappe.get_doc(doctype, docname)
	parent.append("payments", {
		"amount": amount_paid,
		"payment_status": "Completed",
		"razorpay_order_id": razorpay_order_id,
		"razorpay_payment_id": razorpay_payment_id,
		"razorpay_signature": razorpay_signature,
		"payment_date": now,
		"transaction": txn.name,
	})

	# 3. Update total_paid on the parent
	parent.total_paid = (parent.get("total_paid") or 0) + amount_paid

	# 4. Determine payment_status on the parent
	nomination_fee = 0
	if parent.get("award_event"):
		try:
			award_event = frappe.get_doc("CRM Award Event", parent.award_event)
			nomination_fee = award_event.get("nomination_fee") or 0
		except Exception:
			pass

	if nomination_fee > 0:
		if parent.total_paid >= nomination_fee:
			parent.payment_status = "Completed"
		else:
			parent.payment_status = "Partly Paid"
	else:
		parent.payment_status = "Partly Paid"

	parent.save(ignore_permissions=True)
	frappe.db.commit()

	return {
		"status": "success",
		"message": _("Payment of ₹{0} recorded successfully.").format(f"{amount_paid:,.2f}"),
		"transaction": txn.name,
	}


@frappe.whitelist()
def create_razorpay_payment_link(lead_name, amount, mobile = None):
	"""
	Create a Razorpay Payment Link for a CRM Lead and 	return the short URL.
	Uses the Lead name as unique reference_id.
	"""
	lead = frappe.get_doc("CRM Lead", lead_name)
	
	if not amount:
		# Default to nomination fee if available on award event
		if lead.get("award_event"):
			award_event = frappe.get_doc("CRM Award Event", lead.award_event)
			nomination_fee = award_event.get("nomination_fee") or 0
			amount = nomination_fee - (lead.get("total_paid") or 0)
		else:
			frappe.throw(_("Please specify an amount for the payment link."))
	
	amount = float(amount)
	if amount <= 0:
		frappe.throw(_("Nothing left to pay for this Lead."))
	
	client = _get_razorpay_client()
	transaction = frappe.get_doc({
		"doctype":"CRM Razorpay Transaction",
		"amount" : amount,
		"payment_status" : "Pending",
		"reference_doctype": "CRM Lead",
		"reference_docname":lead_name
	}).insert(ignore_permissions=True)
	
	try:
		payment_link = client.payment_link.create({
			"amount": int(amount * 100),
			"currency": "INR",
			"accept_partial": False,
			"description": f"Nomination Fees Payments for {lead_name}",
			"customer": {
				"name": lead.lead_name or lead_name,
				"contact": lead.mobile_no or lead.phone,
				"email": lead.email
			},
			"notify": {
				"sms": True,
				"email": True
			},
			"reminder_enable": True,
			"reference_id": transaction.name, # Critical for mapping back
			"upi_link":True,
			"notes": {
				"transaction_id": transaction.name
			}
		})
		frappe.log_error("Payment Link", payment_link)
		return {
			"status": "success",
			"short_url": payment_link.get("short_url"),
			"payment_link_id": payment_link.get("id")
		}
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), _("Razorpay Payment Link Creation Failed"))
		frappe.throw(_("Could not create Razorpay payment link: {0}").format(str(e)))


@frappe.whitelist()
def get_transactions(doctype, docname):
	"""Return all Razorpay transactions for a given Lead or Deal."""
	frappe.has_permission(doctype, "read", docname, throw=True)

	transactions = frappe.db.get_all(
		"CRM Razorpay Transaction",
		filters={"reference_doctype": doctype, "reference_docname": docname},
		fields=[
			"name",
			"amount",
			"payment_status",
			"razorpay_order_id",
			"razorpay_payment_id",
			"payment_date",
			"creation",
		],
		order_by="payment_date asc",
	)
	return transactions


def sync_transaction_to_parent(doc, method=None):
	"""
	Called via doc_events on_update hook when a CRM Razorpay Transaction is saved.
	Finds the matching child row in the parent Lead/Deal and updates it to match.
	"""
	if getattr(doc.flags, "ignore_sync_to_parent", False):
		return

	if not doc.reference_doctype or not doc.reference_docname:
		return

	parent = frappe.get_doc(doc.reference_doctype, doc.reference_docname)

	updated = False
	for row in parent.get("payments", []):
		if row.get("transaction") == doc.name:
			if (row.amount != doc.amount or
				row.payment_status != doc.payment_status or
				row.razorpay_order_id != doc.razorpay_order_id or
				row.razorpay_payment_id != doc.razorpay_payment_id or
				row.razorpay_signature != doc.razorpay_signature or
				row.payment_date != doc.payment_date):
				
				row.amount = doc.amount
				row.payment_status = doc.payment_status
				row.razorpay_order_id = doc.razorpay_order_id
				row.razorpay_payment_id = doc.razorpay_payment_id
				row.razorpay_signature = doc.razorpay_signature
				row.payment_date = doc.payment_date
				updated = True
			break

	if not updated:
		parent.append("payments", {
			"amount": doc.amount,
			"payment_status": doc.payment_status,
			"razorpay_order_id": doc.razorpay_order_id,
			"razorpay_payment_id": doc.razorpay_payment_id,
			"razorpay_signature": doc.razorpay_signature,
			"payment_date": doc.payment_date,
			"transaction": doc.name,
		})
	# Recalculate total_paid from completed child rows
	parent.total_paid = sum(
		row.amount for row in parent.get("payments", [])
		if row.get("payment_status") == "Completed"
	)

	# Update overall payment_status
	nomination_fee = parent.get("nomination_fee") or 0
	if nomination_fee > 0:
		if parent.total_paid >= nomination_fee:
			parent.payment_status = "Completed"
		elif parent.total_paid > 0:
			parent.payment_status = "Partly Paid"
		else:
			parent.payment_status = "Pending"

	parent.flags.ignore_sync_to_transaction = True
	parent.save(ignore_permissions=True)


def sync_parent_to_transaction(doc, method=None):
	"""
	Called via doc_events on_update hook when a CRM Lead or CRM Deal is saved.
	Iterates over child payments and creates/updates CRM Razorpay Transactions as needed.
	"""
	if getattr(doc.flags, "ignore_sync_to_transaction", False):
		return

	for row in doc.get("payments", []):
		frappe.log_error("Payment rows",row.transaction)
		if not row.transaction:
			# Create new CRM Razorpay Transaction
			txn = frappe.get_doc({
				"doctype": "CRM Razorpay Transaction",
				"reference_doctype": doc.doctype,
				"reference_docname": doc.name,
				"amount": row.amount,
				"payment_status": row.payment_status or "Pending",
				"razorpay_order_id": row.razorpay_order_id,
				"razorpay_payment_id": row.razorpay_payment_id,
				"razorpay_signature": row.razorpay_signature,
				"payment_date": row.payment_date or frappe.utils.now_datetime()
			})
			txn.flags.ignore_sync_to_parent = True
			txn.insert(ignore_permissions=True)
			# Link the new transaction back to the row
			row.db_set("transaction", txn.name)
		else:
			# Sync to existing transaction
			if not frappe.db.exists("CRM Razorpay Transaction", row.transaction):
				continue
			txn = frappe.get_doc("CRM Razorpay Transaction", row.transaction)
			needs_update = False
			
			if txn.amount != row.amount:
				txn.amount = row.amount
				needs_update = True
			if txn.payment_status != row.payment_status:
				txn.payment_status = row.payment_status
				needs_update = True
			if txn.razorpay_order_id != row.razorpay_order_id:
				txn.razorpay_order_id = row.razorpay_order_id
				needs_update = True
			if txn.razorpay_payment_id != row.razorpay_payment_id:
				txn.razorpay_payment_id = row.razorpay_payment_id
				needs_update = True
			if txn.razorpay_signature != row.razorpay_signature:
				txn.razorpay_signature = row.razorpay_signature
				needs_update = True
			if txn.payment_date != row.payment_date:
				txn.payment_date = row.payment_date
				needs_update = True

			if needs_update:
				txn.flags.ignore_sync_to_parent = True
				txn.save(ignore_permissions=True)


@frappe.whitelist()
def sync_recent_payments(hours=None, fetch_all=False):
	"""
	Scheduled job or manual action. Fetches recent Razorpay payments 
	and syncs them to matching CRM Leads based on reference_id.
	"""
	import time
	from frappe.utils import get_datetime
	
	client = _get_razorpay_client()
	
	status_map = {
		"created": "Pending",
		"authorized": "Authorized",
		"captured": "Completed",
		"refunded": "Refunded",
		"failed": "Failed"
	}

	# Get last sync time from settings
	last_sync = frappe.db.get_single_value("FCRM Settings", "last_razorpay_sync")
	if not last_sync and not fetch_all and not hours:
		# If never synced, start from now
		last_sync = frappe.utils.now_datetime()
		frappe.db.set_single_value("FCRM Settings", "last_razorpay_sync", last_sync)
		frappe.db.commit()

	from_time = None
	if fetch_all:
		# Use a very old date for fetch_all
		from_time = 0
	elif hours:
		from_time = int(time.time()) - int(float(hours) * 3600)
	elif last_sync:
		from_time = int(frappe.utils.get_timestamp(last_sync))
	else:
		from_time = int(time.time()) - 3600 # Fallback to 1 hour
		
	# Update last sync time to NOW
	new_sync_time = frappe.utils.now_datetime()

	# Fetch payments
	all_items = []
	skip = 0
	while True:
		try:
			params = {"count": 100, "skip": skip}
			if from_time:
				params["from"] = from_time
				
			payments = client.payment.all(params)
			frappe.log_error("Payments",payments)
			items = payments.get("items", [])
			if not items:
				break
			all_items.extend(items)
			skip += 100
			if len(items) < 100:
				break
		except Exception as e:
			frappe.log_error("Razorpay Sync Fetch Error", frappe.get_traceback())
			break

	for payment in all_items:
		try:
			rzp_payment_id = payment.get("id")
			rzp_order_id = payment.get("order_id")
			amount = payment.get("amount", 0) / 100.0
			status = status_map.get(payment.get("status"), "Pending")
			created_at = get_datetime(payment.get("created_at"))
			email = payment.get("email")
			
			# Mapping mechanism: reference_id (Lead ID)
			transaction_id = payment.get("reference_id")
			
			# Fallback to notes if reference_id is missing (legacy support)
			if not transaction_id:
				notes = payment.get("notes", {}) or {}
				transaction_id = notes.get("transaction_id") or notes.get("booking_id")
			
			frappe.log_error(f"Transaction Id: {transaction_id}",f"Notes: {payment.get("notes", {})}")
			if transaction_id:
				transaction = frappe.get_doc("CRM Razorpay Transaction",transaction_id)
				transaction.payment_status = status
				transaction.razorpay_order_id = rzp_order_id
				transaction.razorpay_payment_id = rzp_payment_id
				transaction.save(ignore_permissions = True)
				
			# else:
			# 	# Doesn't exist. Create it (mapped or unmapped)
			# 	frappe.get_doc({
			# 		"doctype": "CRM Razorpay Transaction",
			# 		"amount": amount,
			# 		"reference_doctype": "CRM Lead",
			# 		"reference_docname": payment.get("notes",{}).get("lead_id",""),
			# 		"payment_status": status,
			# 		"razorpay_order_id": rzp_order_id,
			# 		"razorpay_payment_id": rzp_payment_id,
			# 		"payment_date": created_at,
			# 		"email": email,
			# 	}).insert(ignore_permissions=True)
				
		except Exception as e:
			frappe.log_error(
				f"Razorpay Sync Error for Payment {payment.get('id', 'Unknown')}",
				frappe.get_traceback() + f"\n\nPayload: {payment}"
			)
			continue

	# Successfully synced, update last_sync_time
	frappe.db.set_single_value("FCRM Settings", "last_razorpay_sync", new_sync_time)
	frappe.db.commit()



def _get_razorpay_client():
	key = frappe.conf.get("razorpay_key")
	secret = frappe.conf.get("razorpay_secret")

	if not key or not secret:
		frappe.throw(_("Razorpay API Key or Secret not configured in site_config.json"))

	return razorpay.Client(auth=(key, secret))
