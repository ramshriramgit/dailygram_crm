# Copyright (c) 2024, Frappe Technologies Pvt. Ltd.
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class CRMAwardEvent(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		entry_pass_fees: DF.Currency
		event_date: DF.Date | None
		event_logo: DF.AttachImage | None
		event_name: DF.Data
		nomination_fees: DF.Currency
		show_prefix: DF.Data | None
		status: DF.Literal["Planning", "Open", "Completed", "Cancelled"]
		venue: DF.Data | None
	# end: auto-generated types

	pass
