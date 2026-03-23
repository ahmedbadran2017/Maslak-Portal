"""Client management API for Maslak Portal."""
import frappe
from frappe import _
from maslak_portal.api.utils import (
    require_internal_user, require_maslak_admin, is_maslak_admin,
    validate_pagination, escape_like, sanitize_html
)


@frappe.whitelist()
def get_clients(search=None, client_type=None, market=None, page=1, page_size=20):
    """Get list of Maslak clients (customers with Maslak custom fields)."""
    require_internal_user()
    page, page_size, offset = validate_pagination(page, page_size)

    filters = {}
    if client_type:
        filters["custom_maslak_client_type"] = client_type
    if market:
        filters["custom_sourcing_markets"] = market

    or_filters = None
    if search:
        search = escape_like(search)
        or_filters = [
            ["customer_name", "like", f"%{search}%"],
            ["name", "like", f"%{search}%"],
        ]

    clients = frappe.get_list(
        "Customer",
        filters=filters,
        or_filters=or_filters,
        fields=[
            "name", "customer_name", "territory", "image",
            "custom_maslak_client_type", "custom_sourcing_markets",
            "custom_commission_model", "custom_commission_rate",
            "custom_account_manager", "custom_portal_access",
            "custom_preferred_categories", "modified"
        ],
        order_by="modified desc",
        start=offset,
        page_length=page_size,
    )

    total = frappe.db.count("Customer", filters=filters)

    return {
        "data": clients,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_client(name):
    """Get full client details."""
    require_internal_user()

    customer = frappe.get_doc("Customer", name)

    # Get request/quotation/invoice/shipment counts
    request_count = frappe.db.count("Sourcing Request", {"client": name})
    quotation_count = frappe.db.count("Maslak Quotation", {"client": name})
    invoice_count = frappe.db.count("Maslak Invoice", {"client": name})
    shipment_count = frappe.db.count("Maslak Shipment", {"client": name})

    # Total revenue
    total_revenue = frappe.db.sql(
        "SELECT COALESCE(SUM(grand_total), 0) FROM `tabMaslak Invoice` WHERE client=%s AND status='Paid'",
        name
    )[0][0]

    return {
        "name": customer.name,
        "customer_name": customer.customer_name,
        "territory": customer.territory,
        "image": customer.image,
        "client_type": getattr(customer, "custom_maslak_client_type", "") or "",
        "sourcing_markets": getattr(customer, "custom_sourcing_markets", "") or "",
        "commission_model": getattr(customer, "custom_commission_model", "") or "",
        "commission_rate": getattr(customer, "custom_commission_rate", 0) or 0,
        "account_manager": getattr(customer, "custom_account_manager", "") or "",
        "portal_access": getattr(customer, "custom_portal_access", "Disabled") or "Disabled",
        "preferred_categories": getattr(customer, "custom_preferred_categories", "") or "",
        "agreement_document": getattr(customer, "custom_agreement_document", "") or "",
        "stats": {
            "requests": request_count,
            "quotations": quotation_count,
            "invoices": invoice_count,
            "shipments": shipment_count,
            "total_revenue": total_revenue,
        },
        "creation": str(customer.creation),
        "modified": str(customer.modified),
    }


@frappe.whitelist()
def update_client(name, data):
    """Update client Maslak-specific fields."""
    require_internal_user()

    if isinstance(data, str):
        import json
        data = json.loads(data)

    customer = frappe.get_doc("Customer", name)

    allowed_fields = [
        "custom_maslak_client_type", "custom_sourcing_markets",
        "custom_commission_model", "custom_commission_rate",
        "custom_account_manager", "custom_portal_access",
        "custom_preferred_categories",
    ]

    for field in allowed_fields:
        if field in data:
            value = data[field]
            if isinstance(value, str):
                value = sanitize_html(value)
            customer.set(field, value)

    customer.save(ignore_permissions=True)
    return {"success": True}


@frappe.whitelist()
def setup_client_portal_access(customer_name, email, password):
    """Set up portal access for a client. Creates user if needed."""
    require_maslak_admin()

    customer = frappe.get_doc("Customer", customer_name)

    # Create or update user
    if not frappe.db.exists("User", email):
        user = frappe.get_doc({
            "doctype": "User",
            "email": email,
            "first_name": customer.customer_name,
            "user_type": "Website User",
            "send_welcome_email": 0,
        })
        user.append("roles", {"role": "Maslak Client"})
        user.insert(ignore_permissions=True)

        from frappe.utils.password import update_password
        update_password(email, password)
    else:
        user = frappe.get_doc("User", email)
        if not any(r.role == "Maslak Client" for r in user.roles):
            user.append("roles", {"role": "Maslak Client"})
            user.save(ignore_permissions=True)

    # Link user to customer via Portal User
    existing = frappe.db.get_value(
        "Portal User",
        {"user": email, "parenttype": "Customer", "parent": customer_name},
        "name"
    )
    if not existing:
        customer.append("portal_users", {"user": email})

    customer.custom_portal_access = "Enabled"
    customer.custom_portal_password_set = 1
    customer.save(ignore_permissions=True)

    return {"success": True, "message": f"Portal access enabled for {email}"}
