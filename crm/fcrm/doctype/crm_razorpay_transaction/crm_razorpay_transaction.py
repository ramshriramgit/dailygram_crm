# Copyright (c) 2024, Frappe Technologies Pvt. Ltd.
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CRMRazorpayTransaction(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		amended_from: DF.Link | None
		amount: DF.Currency
		payment_date: DF.Datetime | None
		payment_status: DF.Literal["Pending", "Authorized", "Completed", "Failed", "Refunded"]
		razorpay_order_id: DF.Data | None
		razorpay_payment_id: DF.Data | None
		razorpay_signature: DF.Data | None
		reference_docname: DF.DynamicLink | None
		reference_doctype: DF.Literal["CRM Lead", "CRM Deal"]
	# end: auto-generated types

	def on_submit(self):
		"""Add a new payment row to the parent Lead/Deal when transaction is submitted."""
		if not self.reference_doctype or not self.reference_docname:
			return

		parent = frappe.get_doc(self.reference_doctype, self.reference_docname)

		# Add a new row to the payments child table
		parent.append("payments", {
			"transaction": self.name,
			"amount": self.amount,
			"payment_status": self.payment_status,
			"razorpay_order_id": self.razorpay_order_id,
			"razorpay_payment_id": self.razorpay_payment_id,
			"razorpay_signature": self.razorpay_signature,
			"payment_date": self.payment_date
		})

		# Recalculate total_paid from all completed payments
		parent.total_paid = sum(
			row.amount or 0
			for row in parent.get("payments", [])
			if row.payment_status == "Completed"
		)

		# Update overall payment_status
		nomination_fee = parent.get("nomination_fee") or 0
		if nomination_fee > 0:
			if parent.total_paid >= nomination_fee:
				parent.payment_status = "Completed"
			elif parent.total_paid > 0:
				parent.payment_status = "Partly Paid"
			else:
				parent.payment_status = "Unpaid"

		parent.save(ignore_permissions=True)