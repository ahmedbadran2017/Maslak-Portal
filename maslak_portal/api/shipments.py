"""Shipment API for Maslak Portal."""
import json
import frappe
from frappe import _
from frappe.utils import now_datetime
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name,
    validate_pagination, escape_like, sanitize_html, require_internal_user
)


@frappe.whitelist()
def get_shipments(status=None, client=None, shipping_method=None,
                  search=None, page=1, page_size=20):
    """Get list of shipments."""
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
    if shipping_method:
        filters["shipping_method"] = shipping_method
    if search:
        search = escape_like(search)
        filters["name"] = ("like", f"%{search}%")

    shipments = frappe.get_list(
        "Maslak Shipment",
        filters=filters,
        fields=[
            "name", "invoice", "client", "client_name",
            "status", "shipping_method", "carrier", "tracking_number",
            "origin_port", "destination_port", "etd", "eta",
            "actual_departure", "actual_arrival", "modified"
        ],
        order_by="modified desc",
        start=offset,
        page_length=page_size,
    )

    total = frappe.db.count("Maslak Shipment", filters=filters)

    return {
        "data": shipments,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_shipment(name):
    """Get a single shipment with full details."""
    doc = frappe.get_doc("Maslak Shipment", name)

    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        if doc.client != customer_name:
            frappe.throw(_("Access denied"), frappe.PermissionError)

    documents = []
    for d in doc.documents:
        documents.append({
            "document_type": d.document_type,
            "document_file": d.document_file,
            "notes": d.notes,
        })

    status_updates = []
    for s in doc.status_updates:
        status_updates.append({
            "date": str(s.date) if s.date else "",
            "status": s.status,
            "location": s.location,
            "notes": s.notes,
            "updated_by": s.updated_by,
            "photo": s.photo,
        })

    return {
        "name": doc.name,
        "invoice": doc.invoice,
        "client": doc.client,
        "client_name": doc.client_name,
        "status": doc.status,
        "shipping_method": doc.shipping_method,
        "carrier": doc.carrier,
        "tracking_number": doc.tracking_number,
        "container_number": doc.container_number,
        "bl_number": doc.bl_number,
        "origin_port": doc.origin_port,
        "destination_port": doc.destination_port,
        "etd": str(doc.etd) if doc.etd else "",
        "eta": str(doc.eta) if doc.eta else "",
        "actual_departure": str(doc.actual_departure) if doc.actual_departure else "",
        "actual_arrival": str(doc.actual_arrival) if doc.actual_arrival else "",
        "weight_kg": doc.weight_kg,
        "cbm": doc.cbm,
        "packages_count": doc.packages_count,
        "documents": documents,
        "status_updates": status_updates,
        "creation": str(doc.creation),
        "modified": str(doc.modified),
    }


@frappe.whitelist()
def create_shipment(client, invoice=None, shipping_method=None, carrier=None,
                    tracking_number=None, origin_port=None, destination_port=None,
                    etd=None, eta=None, weight_kg=None, cbm=None, packages_count=None):
    """Create a new shipment. Only internal users."""
    require_internal_user()

    doc = frappe.get_doc({
        "doctype": "Maslak Shipment",
        "client": client,
        "invoice": invoice,
        "shipping_method": shipping_method,
        "carrier": sanitize_html(carrier) if carrier else None,
        "tracking_number": sanitize_html(tracking_number) if tracking_number else None,
        "origin_port": sanitize_html(origin_port) if origin_port else None,
        "destination_port": sanitize_html(destination_port) if destination_port else None,
        "etd": etd,
        "eta": eta,
        "weight_kg": weight_kg,
        "cbm": cbm,
        "packages_count": packages_count,
        "status": "Preparing",
    })

    # Add initial status log
    doc.append("status_updates", {
        "date": now_datetime(),
        "status": "Preparing",
        "location": origin_port or "",
        "notes": "Shipment created",
        "updated_by": frappe.session.user,
    })

    doc.insert(ignore_permissions=True)
    return {"success": True, "name": doc.name}


@frappe.whitelist()
def update_shipment_status(name, status, location=None, notes=None, photo=None):
    """Update shipment status and add to status log."""
    require_internal_user()

    valid_statuses = [
        "Preparing", "Quality Check", "At Warehouse", "Customs Clearance",
        "In Transit", "Arrived at Port", "Last Mile", "Delivered", "Cancelled"
    ]
    if status not in valid_statuses:
        frappe.throw(_("Invalid status: {0}").format(status))

    doc = frappe.get_doc("Maslak Shipment", name)
    doc.status = status

    # Add status log entry
    doc.append("status_updates", {
        "date": now_datetime(),
        "status": status,
        "location": sanitize_html(location) if location else "",
        "notes": sanitize_html(notes) if notes else "",
        "updated_by": frappe.session.user,
    })

    if status == "Delivered":
        doc.actual_arrival = frappe.utils.today()

    doc.save(ignore_permissions=True)
    return {"success": True, "status": doc.status}


@frappe.whitelist()
def update_shipment_tracking(name, carrier=None, tracking_number=None,
                              container_number=None, bl_number=None,
                              etd=None, eta=None):
    """Update shipment tracking details."""
    require_internal_user()

    doc = frappe.get_doc("Maslak Shipment", name)
    if carrier is not None:
        doc.carrier = sanitize_html(carrier)
    if tracking_number is not None:
        doc.tracking_number = sanitize_html(tracking_number)
    if container_number is not None:
        doc.container_number = sanitize_html(container_number)
    if bl_number is not None:
        doc.bl_number = sanitize_html(bl_number)
    if etd is not None:
        doc.etd = etd
    if eta is not None:
        doc.eta = eta

    doc.save(ignore_permissions=True)
    return {"success": True}
