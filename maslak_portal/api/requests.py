"""Sourcing Request API for Maslak Portal."""
import frappe
from frappe import _
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name,
    validate_pagination, escape_like, sanitize_html, require_internal_user
)


@frappe.whitelist()
def get_requests(status=None, client=None, market=None, priority=None,
                 search=None, page=1, page_size=20):
    """Get list of sourcing requests. Admins/AMs see all, clients see their own."""
    page, page_size, offset = validate_pagination(page, page_size)
    user = frappe.session.user

    filters = {}
    is_admin = is_maslak_admin()
    is_am = is_account_manager()

    if not is_admin and not is_am:
        # Client: only see their own requests
        customer_name = get_client_customer_name()
        filters["client"] = customer_name
    else:
        if client:
            filters["client"] = client

    if status:
        filters["status"] = status
    if market:
        filters["sourcing_market"] = market
    if priority:
        filters["priority"] = priority

    if search:
        search = escape_like(search)
        filters["name"] = ("like", f"%{search}%")

    requests = frappe.get_list(
        "Sourcing Request",
        filters=filters,
        fields=[
            "name", "client", "client_name", "account_manager",
            "request_date", "priority", "status", "sourcing_market",
            "target_budget", "target_delivery_date", "modified"
        ],
        order_by="modified desc",
        start=offset,
        page_length=page_size,
    )

    total = frappe.db.count("Sourcing Request", filters=filters)

    return {
        "data": requests,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_request(name):
    """Get a single sourcing request with items."""
    doc = frappe.get_doc("Sourcing Request", name)

    # Access check: admin/AM can see all, client can only see their own
    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        if doc.client != customer_name:
            frappe.throw(_("Access denied"), frappe.PermissionError)

    items = []
    for item in doc.items:
        items.append({
            "item_description": item.item_description,
            "category": item.category,
            "quantity": item.quantity,
            "unit": item.unit,
            "target_price": item.target_price,
            "specifications": item.specifications,
            "reference_image": item.reference_image,
            "notes": item.notes,
        })

    return {
        "name": doc.name,
        "client": doc.client,
        "client_name": doc.client_name,
        "account_manager": doc.account_manager,
        "request_date": str(doc.request_date) if doc.request_date else "",
        "priority": doc.priority,
        "status": doc.status,
        "sourcing_market": doc.sourcing_market,
        "target_budget": doc.target_budget,
        "target_delivery_date": str(doc.target_delivery_date) if doc.target_delivery_date else "",
        "notes": doc.notes,
        "items": items,
        "creation": str(doc.creation),
        "modified": str(doc.modified),
    }


@frappe.whitelist()
def create_request(client, items, priority="Normal", sourcing_market=None,
                   target_budget=None, target_delivery_date=None, notes=None):
    """Create a new sourcing request. Only internal users can create."""
    require_internal_user()

    if isinstance(items, str):
        import json
        items = json.loads(items)

    if not items:
        frappe.throw(_("At least one item is required"))

    doc = frappe.get_doc({
        "doctype": "Sourcing Request",
        "client": client,
        "account_manager": frappe.session.user,
        "priority": priority,
        "sourcing_market": sourcing_market,
        "target_budget": target_budget,
        "target_delivery_date": target_delivery_date,
        "notes": sanitize_html(notes) if notes else None,
        "status": "Draft",
    })

    for item in items:
        doc.append("items", {
            "item_description": sanitize_html(item.get("item_description", "")),
            "category": item.get("category", ""),
            "quantity": item.get("quantity", 0),
            "unit": item.get("unit", "PCS"),
            "target_price": item.get("target_price", 0),
            "specifications": sanitize_html(item.get("specifications", "")),
            "notes": sanitize_html(item.get("notes", "")),
        })

    doc.insert(ignore_permissions=True)
    return {"success": True, "name": doc.name}


@frappe.whitelist()
def update_request_status(name, status):
    """Update the status of a sourcing request."""
    require_internal_user()

    valid_statuses = ["Draft", "Sourcing", "Quoted", "Approved", "Ordered", "Closed", "Cancelled"]
    if status not in valid_statuses:
        frappe.throw(_("Invalid status: {0}").format(status))

    doc = frappe.get_doc("Sourcing Request", name)
    doc.status = status
    doc.save(ignore_permissions=True)

    return {"success": True, "status": doc.status}
