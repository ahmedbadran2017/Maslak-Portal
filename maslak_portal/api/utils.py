"""Shared utilities for the Maslak Portal API."""
import frappe
from frappe import _


def escape_like(value):
    """Escape LIKE special characters in search strings."""
    if not value:
        return value
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )


def validate_date_range(from_date, to_date):
    """Validate that from_date is not after to_date."""
    if from_date and to_date and str(from_date) > str(to_date):
        frappe.throw(_("Start date must be before or equal to end date"))


def validate_pagination(page=1, page_size=20, max_page_size=100):
    """Validate and normalize pagination parameters."""
    try:
        page = max(1, int(page))
    except (TypeError, ValueError):
        page = 1
    try:
        page_size = min(max(1, int(page_size)), max_page_size)
    except (TypeError, ValueError):
        page_size = 20
    offset = (page - 1) * page_size
    return page, page_size, offset


def sanitize_html(value):
    """Strip dangerous HTML/script tags from text input."""
    if not value:
        return value
    return frappe.utils.strip_html_tags(str(value))


def validate_file_content(uploaded_file, allowed_types, max_size_mb=2):
    """Validate uploaded file by checking magic bytes."""
    if not uploaded_file:
        frappe.throw(_("No file uploaded"))

    uploaded_file.seek(0, 2)
    file_size = uploaded_file.tell()
    uploaded_file.seek(0)

    if file_size > max_size_mb * 1024 * 1024:
        frappe.throw(_("File must be smaller than {0}MB").format(max_size_mb))
    if file_size == 0:
        frappe.throw(_("File is empty"))

    header = uploaded_file.read(32)
    uploaded_file.seek(0)

    for type_name, signatures in allowed_types.items():
        for sig in signatures:
            if header.startswith(sig):
                return type_name

    allowed_names = ", ".join(allowed_types.keys()).upper()
    frappe.throw(_("Invalid file type. Allowed: {0}").format(allowed_names))


IMAGE_TYPES = {
    "jpeg": [b"\xff\xd8\xff"],
    "png": [b"\x89PNG"],
    "webp": [b"RIFF"],
}

DOCUMENT_TYPES = {
    "pdf": [b"%PDF"],
    "jpeg": [b"\xff\xd8\xff"],
    "png": [b"\x89PNG"],
}


def is_maslak_admin():
    """Check if current user has admin access."""
    user = frappe.session.user
    if not user or user == "Guest":
        return False
    return bool(set(frappe.get_roles(user)) & {"Maslak Admin", "System Manager"})


def require_maslak_admin():
    """Throw PermissionError if user is not an admin."""
    if not is_maslak_admin():
        frappe.throw(_("Admin access required"), frappe.PermissionError)


def is_account_manager():
    """Check if current user is an account manager."""
    user = frappe.session.user
    if not user or user == "Guest":
        return False
    return bool(set(frappe.get_roles(user)) & {"Maslak Account Manager", "Maslak Admin", "System Manager"})


def require_internal_user():
    """Throw if user is not admin or account manager."""
    if not is_account_manager():
        frappe.throw(_("Internal access required"), frappe.PermissionError)


def get_client_customer_name():
    """Get the Customer name linked to the current logged-in client user.

    Clients are linked via the Portal User child table on Customer.
    """
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw(_("Please log in"), frappe.AuthenticationError)

    customer = frappe.db.get_value(
        "Portal User",
        {"user": user, "parenttype": "Customer"},
        "parent"
    )
    if not customer:
        frappe.throw(_("No client account found for this user"), frappe.PermissionError)

    portal_access = frappe.db.get_value("Customer", customer, "custom_portal_access")
    if portal_access != "Enabled":
        frappe.throw(_("Your portal access is disabled. Please contact your account manager."), frappe.PermissionError)

    return customer
