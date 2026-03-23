"""Quotation API for Maslak Portal."""
import json
import frappe
from frappe import _
from frappe.utils import now_datetime
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name,
    validate_pagination, escape_like, sanitize_html, require_internal_user
)


@frappe.whitelist()
def get_quotations(status=None, client=None, search=None, page=1, page_size=20):
    """Get list of quotations."""
    page, page_size, offset = validate_pagination(page, page_size)

    filters = {}
    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        filters["client"] = customer_name
    else:
        if client:
            filters["client"] = client

    if status:
        filters["status"] = status
    if search:
        search = escape_like(search)
        filters["name"] = ("like", f"%{search}%")

    quotations = frappe.get_list(
        "Maslak Quotation",
        filters=filters,
        fields=[
            "name", "sourcing_request", "client", "client_name",
            "status", "revision_number", "validity_date",
            "subtotal", "commission_amount", "shipping_estimate",
            "grand_total", "modified"
        ],
        order_by="modified desc",
        start=offset,
        page_length=page_size,
    )

    total = frappe.db.count("Maslak Quotation", filters=filters)

    return {
        "data": quotations,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_quotation(name):
    """Get a single quotation with items."""
    doc = frappe.get_doc("Maslak Quotation", name)

    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        if doc.client != customer_name:
            frappe.throw(_("Access denied"), frappe.PermissionError)

    items = []
    for item in doc.items:
        items.append({
            "item_description": item.item_description,
            "supplier": item.supplier,
            "supplier_name": item.supplier_name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "total_price": item.total_price,
            "supplier_lead_time": item.supplier_lead_time,
            "moq": item.moq,
            "sample_available": item.sample_available,
            "notes": item.notes,
        })

    return {
        "name": doc.name,
        "sourcing_request": doc.sourcing_request,
        "client": doc.client,
        "client_name": doc.client_name,
        "status": doc.status,
        "revision_number": doc.revision_number,
        "validity_date": str(doc.validity_date) if doc.validity_date else "",
        "subtotal": doc.subtotal,
        "commission_rate": doc.commission_rate,
        "commission_amount": doc.commission_amount,
        "shipping_estimate": doc.shipping_estimate,
        "grand_total": doc.grand_total,
        "client_feedback": doc.client_feedback,
        "approved_by": doc.approved_by,
        "approved_date": str(doc.approved_date) if doc.approved_date else "",
        "items": items,
        "creation": str(doc.creation),
        "modified": str(doc.modified),
    }


@frappe.whitelist()
def create_quotation(sourcing_request, client, items, commission_rate=0,
                     shipping_estimate=0, validity_date=None):
    """Create a new quotation. Only internal users."""
    require_internal_user()

    if isinstance(items, str):
        items = json.loads(items)
    if not items:
        frappe.throw(_("At least one item is required"))

    doc = frappe.get_doc({
        "doctype": "Maslak Quotation",
        "sourcing_request": sourcing_request,
        "client": client,
        "commission_rate": commission_rate,
        "shipping_estimate": shipping_estimate,
        "validity_date": validity_date,
        "status": "Draft",
    })

    subtotal = 0
    for item in items:
        qty = float(item.get("quantity", 0))
        price = float(item.get("unit_price", 0))
        total = qty * price
        subtotal += total

        doc.append("items", {
            "item_description": sanitize_html(item.get("item_description", "")),
            "supplier": item.get("supplier"),
            "quantity": qty,
            "unit_price": price,
            "total_price": total,
            "supplier_lead_time": item.get("supplier_lead_time"),
            "moq": item.get("moq"),
            "sample_available": item.get("sample_available", 0),
            "notes": sanitize_html(item.get("notes", "")),
        })

    doc.subtotal = subtotal
    doc.commission_amount = subtotal * (float(commission_rate) / 100) if commission_rate else 0
    doc.grand_total = subtotal + doc.commission_amount + float(shipping_estimate or 0)

    doc.insert(ignore_permissions=True)

    # Update sourcing request status
    frappe.db.set_value("Sourcing Request", sourcing_request, "status", "Quoted")

    return {"success": True, "name": doc.name}


@frappe.whitelist()
def update_quotation_status(name, status, feedback=None):
    """Update quotation status. Clients can approve/reject, admins can do all."""
    valid_statuses = ["Draft", "Sent", "Under Review", "Approved", "Revised", "Rejected"]
    if status not in valid_statuses:
        frappe.throw(_("Invalid status: {0}").format(status))

    doc = frappe.get_doc("Maslak Quotation", name)

    # Clients can only approve or reject
    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        if doc.client != customer_name:
            frappe.throw(_("Access denied"), frappe.PermissionError)
        if status not in ["Approved", "Rejected"]:
            frappe.throw(_("You can only approve or reject quotations"), frappe.PermissionError)

    doc.status = status
    if feedback:
        doc.client_feedback = sanitize_html(feedback)

    if status == "Approved":
        doc.approved_by = frappe.session.user
        doc.approved_date = now_datetime()
        # Update sourcing request
        if doc.sourcing_request:
            frappe.db.set_value("Sourcing Request", doc.sourcing_request, "status", "Approved")

    doc.save(ignore_permissions=True)
    return {"success": True, "status": doc.status}
