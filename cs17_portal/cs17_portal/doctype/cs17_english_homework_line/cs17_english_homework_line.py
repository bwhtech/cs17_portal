# Copyright (c) 2026, developers@bwh.tech and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class CS17EnglishHomeworkLine(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		answer: DF.SmallText | None
		answer_audio: DF.Attach | None
		audio: DF.Attach | None
		feedback: DF.SmallText | None
		is_done: DF.Check
		is_right: DF.Check
		kind: DF.Literal["Say", "Write"]
		meaning: DF.SmallText | None
		parent: DF.Data
		parentfield: DF.Data
		parenttype: DF.Data
		pieces: DF.JSON | None
		sentence: DF.SmallText | None
		tries: DF.Int
	# end: auto-generated types

	_DOCTYPE_NAME = "CS17 English Homework Line"
