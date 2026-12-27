# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class CS17EnglishCall(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		from cs17_portal.cs17_portal.doctype.cs17_english_homework_line.cs17_english_homework_line import (
			CS17EnglishHomeworkLine,
		)

		character: DF.Literal["Maya", "Oscar"]
		concern: DF.SmallText | None
		conversation_id: DF.Data | None
		corrections: DF.JSON | None
		dropped: DF.Check
		duration: DF.Int
		homework: DF.Table[CS17EnglishHomeworkLine]
		level: DF.Data | None
		partner: DF.Data | None
		praise: DF.SmallText | None
		recording: DF.Attach | None
		remember: DF.SmallText | None
		scenario: DF.Link | None
		started_at: DF.Datetime | None
		status: DF.Literal["In Progress", "Reviewing", "Done", "Not Connected"]
		student: DF.Link
		suggested_level: DF.Data | None
		transcript: DF.JSON | None
		words: DF.JSON | None
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Call"
