import frappe


def get_home_page_after_login(user: str) -> str | None:
	"""Helpdesk's hook sends its agents to /helpdesk. The app installed last answers first."""
	if user != "Guest":
		return frappe.db.get_single_value("Website Settings", "home_page") or "me"
