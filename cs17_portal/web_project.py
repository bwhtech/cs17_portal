import base64
import binascii
import io
import posixpath
import zipfile

import frappe
from frappe import _
from frappe.rate_limiter import rate_limit
from frappe.utils import now_datetime

from cs17_portal.api import read_project_file, replace_project_file, require_owned_project
from cs17_portal.cs17_portal.doctype.cs17_assignment_submission.cs17_assignment_submission import (
	SUBMISSION_EXTENSIONS,
)
from cs17_portal.submission_archive import MAX_IMAGE_PREVIEW_SIZE, MAX_PREVIEW_SIZE, read_archive

IMAGE_EXTENSIONS = SUBMISSION_EXTENSIONS["Image"]
SITE_EXTENSIONS = (".html", ".htm", ".css", ".svg", *IMAGE_EXTENSIONS)
MAX_SITE_FILES = 100
MAX_SITE_SIZE = 5 * 1024 * 1024


@frappe.whitelist(methods=["GET"])
def get_web_project(project: str) -> dict:
	project_doc = require_owned_web_project(project)
	return {
		"name": project_doc.name,
		"project_title": project_doc.project_title,
		"last_saved_at": project_doc.last_saved_at,
		"files": read_archive(read_site(project_doc.name, project_doc.site_file)),
	}


@frappe.whitelist(methods=["POST"])
@rate_limit(key="project", limit=120, seconds=60, methods=["POST"], ip_based=False)
def save_web_project(project: str, files: dict[str, str | None]) -> dict:
	"""Write the changed files only: a path with no content is a deleted file."""
	project_doc = require_owned_web_project(project)
	with zipfile.ZipFile(io.BytesIO(read_site(project_doc.name, project_doc.site_file))) as archive:
		site = {path: archive.read(path) for path in archive.namelist()}

	for path, content in files.items():
		if content is None:
			site.pop(path, None)
		else:
			site[path] = decode_site_file(path, content)

	if len(site) > MAX_SITE_FILES:
		frappe.throw(_("A project can hold {0} files.").format(MAX_SITE_FILES))
	if sum(len(content) for content in site.values()) > MAX_SITE_SIZE:
		frappe.throw(_("Keep the project under 5 MB. Use smaller images."))

	replace_project_file(
		project_doc, "site_file", f"{project_doc.name}.zip", base64.b64encode(zip_site(site)).decode()
	)
	project_doc.last_saved_at = now_datetime()
	project_doc.save(ignore_permissions=True)
	return {"name": project_doc.name, "last_saved_at": project_doc.last_saved_at}


def require_owned_web_project(project: str) -> "frappe.model.document.Document":
	project_doc = require_owned_project(project)
	if project_doc.project_type != "Web":
		frappe.throw(_("This is not a web project."))
	return project_doc


def read_site(project: str, site_file: str | None) -> bytes:
	if not site_file:
		return zip_site({"index.html": b"", "style.css": b""})
	return read_project_file(project, site_file)[1]


def zip_site(site: dict[str, bytes]) -> bytes:
	archive_file = io.BytesIO()
	with zipfile.ZipFile(archive_file, "w", zipfile.ZIP_DEFLATED) as archive:
		for path, content in site.items():
			archive.writestr(path, content)
	return archive_file.getvalue()


def decode_site_file(path: str, content: str) -> bytes:
	if (
		len(path) > 140
		or "\\" in path
		or path.startswith(("/", "../"))
		or posixpath.normpath(path) != path
		or not path.lower().endswith(SITE_EXTENSIONS)
	):
		frappe.throw(_("{0} cannot be added. Use HTML, CSS and image files.").format(path))

	if not path.lower().endswith(IMAGE_EXTENSIONS):
		if len(content.encode()) > MAX_PREVIEW_SIZE:
			frappe.throw(_("{0} is larger than 512 KB.").format(path))
		return content.encode()

	try:
		image = base64.b64decode(content.partition(",")[2], validate=True)
	except binascii.Error:
		frappe.throw(_("{0} could not be read.").format(path))
	if len(image) > MAX_IMAGE_PREVIEW_SIZE:
		frappe.throw(_("{0} is larger than 2 MB.").format(path))
	return image
