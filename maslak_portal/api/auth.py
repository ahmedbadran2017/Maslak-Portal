"""Authentication and session management for Maslak Portal."""
import frappe
from frappe import _
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name, sanitize_html
)


@frappe.whitelist()
def get_session_info():
    """Get session info for the current user."""
    user = frappe.session.user
    if not user or user == "Guest":
        frappe.throw(_("Please log in"), frappe.AuthenticationError)

    admin = is_maslak_admin()
    am = is_account_manager()

    # Try to get client info (may not exist for admin/AM users)
    client_data = None
    customer_name = frappe.db.get_value(
        "Portal User",
        {"user": user, "parenttype": "Customer"},
        "parent"
    )
    if customer_name:
        try:
            client_data = _get_client_profile(customer_name)
        except Exception:
            client_data = None

    return {
        "user": user,
        "full_name": frappe.db.get_value("User", user, "full_name"),
        "is_admin": admin,
        "is_account_manager": am,
        "is_client": client_data is not None and not admin and not am,
        "client": client_data,
    }


def _get_client_profile(customer_name):
    """Build client profile dict."""
    customer = frappe.get_doc("Customer", customer_name)
    return {
        "name": customer.name,
        "customer_name": customer.customer_name,
        "client_type": getattr(customer, "custom_maslak_client_type", "") or "",
        "sourcing_markets": getattr(customer, "custom_sourcing_markets", "") or "",
        "commission_model": getattr(customer, "custom_commission_model", "") or "",
        "commission_rate": getattr(customer, "custom_commission_rate", 0) or 0,
        "account_manager": getattr(customer, "custom_account_manager", "") or "",
        "portal_access": getattr(customer, "custom_portal_access", "Disabled") or "Disabled",
        "preferred_categories": getattr(customer, "custom_preferred_categories", "") or "",
        "territory": customer.territory or "",
        "image": customer.image or "",
    }


@frappe.whitelist()
def get_current_client():
    """Get the client profile for the currently logged-in client user."""
    customer_name = get_client_customer_name()
    return _get_client_profile(customer_name)


@frappe.whitelist(allow_guest=True)
def client_login(email, password):
    """Client portal login - validates credentials and checks portal access."""
    if not email or not password:
        frappe.throw(_("Email and password are required"))

    # Use standard Frappe login
    from frappe.auth import LoginManager
    login_manager = LoginManager()
    login_manager.authenticate(email, password)
    login_manager.post_login()

    # Check if user has portal access
    customer_name = frappe.db.get_value(
        "Portal User",
        {"user": email, "parenttype": "Customer"},
        "parent"
    )

    user_roles = frappe.get_roles(email)
    is_admin = bool(set(user_roles) & {"Maslak Admin", "System Manager"})
    is_am = "Maslak Account Manager" in user_roles

    if not customer_name and not is_admin and not is_am:
        frappe.throw(_("No portal access configured for this account"))

    return {
        "success": True,
        "user": email,
        "is_admin": is_admin,
        "is_account_manager": is_am,
        "is_client": customer_name is not None and not is_admin and not is_am,
    }
