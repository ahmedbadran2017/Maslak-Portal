"""Invoice API for Maslak Portal."""
import json
import frappe
from frappe import _
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name,
    validate_pagination, escape_like, sanitize_html, require_internal_user
)


@frappe.whitelist()
def get_invoices(status=None, client=None, invoice_type=None,
                 search=None, page=1, page_size=20):
    """Get list of invoices."""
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
    if invoice_type:
        filters["invoice_type"] = invoice_type
    if search:
        search = escape_like(search)
        filters["name"] = ("like", f"%{search}%")

    invoices = frappe.get_list(
        "Maslak Invoice",
        filters=filters,
        fields=[
            "name", "quotation", "client", "client_name",
            "invoice_date", "due_date", "status", "invoice_type",
            "grand_total", "paid_amount", "balance", "modified"
        ],
        order_by="modified desc",
        start=offset,
        page_length=page_size,
    )

    total = frappe.db.count("Maslak Invoice", filters=filters)

    return {
        "data": invoices,
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@frappe.whitelist()
def get_invoice(name):
    """Get a single invoice with items."""
    doc = frappe.get_doc("Maslak Invoice", name)

    if not is_maslak_admin() and not is_account_manager():
        customer_name = get_client_customer_name()
        if doc.client != customer_name:
            frappe.throw(_("Access denied"), frappe.PermissionError)

    items = []
    for item in doc.items:
        items.append({
            "item_description": item.item_description,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "total_price": item.total_price,
            "notes": item.notes,
        })

    return {
        "name": doc.name,
        "quotation": doc.quotation,
        "client": doc.client,
        "client_name": doc.client_name,
        "invoice_date": str(doc.invoice_date) if doc.invoice_date else "",
        "due_date": str(doc.due_date) if doc.due_date else "",
        "status": doc.status,
        "invoice_type": doc.invoice_type,
        "subtotal": doc.subtotal,
        "commission": doc.commission,
        "shipping_cost": doc.shipping_cost,
        "customs_fees": doc.customs_fees,
        "grand_total": doc.grand_total,
        "payment_method": doc.payment_method,
        "payment_reference": doc.payment_reference,
        "paid_amount": doc.paid_amount,
        "balance": doc.balance,
        "items": items,
        "creation": str(doc.creation),
        "modified": str(doc.modified),
    }


@frappe.whitelist()
def create_invoice(client, items, quotation=None, invoice_type="Proforma",
                   due_date=None, commission=0, shipping_cost=0, customs_fees=0,
                   payment_method=None):
    """Create a new invoice. Only internal users."""
    require_internal_user()

    if isinstance(items, str):
        items = json.loads(items)
    if not items:
        frappe.throw(_("At least one item is required"))

    doc = frappe.get_doc({
        "doctype": "Maslak Invoice",
        "quotation": quotation,
        "client": client,
        "invoice_type": invoice_type,
        "due_date": due_date,
        "commission": commission,
        "shipping_cost": shipping_cost,
        "customs_fees": customs_fees,
        "payment_method": payment_method,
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
            "quantity": qty,
            "unit_price": price,
            "total_price": total,
            "notes": sanitize_html(item.get("notes", "")),
        })

    doc.subtotal = subtotal
    doc.grand_total = subtotal + float(commission or 0) + float(shipping_cost or 0) + float(customs_fees or 0)
    doc.balance = doc.grand_total

    doc.insert(ignore_permissions=True)
    return {"success": True, "name": doc.name}


@frappe.whitelist()
def record_payment(name, amount, payment_method=None, payment_reference=None):
    """Record a payment against an invoice."""
    require_internal_user()

    doc = frappe.get_doc("Maslak Invoice", name)
    amount = float(amount)

    doc.paid_amount = (doc.paid_amount or 0) + amount
    doc.balance = (doc.grand_total or 0) - doc.paid_amount
    if payment_method:
        doc.payment_method = payment_method
    if payment_reference:
        doc.payment_reference = payment_reference

    if doc.balance <= 0:
        doc.status = "Paid"
        doc.balance = 0
    elif doc.paid_amount > 0:
        doc.status = "Partially Paid"

    doc.save(ignore_permissions=True)
    return {"success": True, "status": doc.status, "balance": doc.balance}
