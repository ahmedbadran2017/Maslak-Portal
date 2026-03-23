"""Dashboard API for Maslak Portal — KPIs and summary data."""
import frappe
from frappe import _
from maslak_portal.api.utils import (
    is_maslak_admin, is_account_manager, get_client_customer_name
)


@frappe.whitelist()
def get_admin_dashboard():
    """Get admin dashboard KPIs and summaries."""
    if not is_maslak_admin() and not is_account_manager():
        frappe.throw(_("Access denied"), frappe.PermissionError)

    # Client counts
    total_clients = frappe.db.count("Customer", {"custom_portal_access": "Enabled"})

    # Request stats
    total_requests = frappe.db.count("Sourcing Request")
    active_requests = frappe.db.count("Sourcing Request", {"status": ["in", ["Draft", "Sourcing", "Quoted"]]})

    # Quotation stats
    total_quotations = frappe.db.count("Maslak Quotation")
    pending_quotations = frappe.db.count("Maslak Quotation", {"status": ["in", ["Sent", "Under Review"]]})

    # Invoice stats
    total_invoices = frappe.db.count("Maslak Invoice")
    total_revenue = frappe.db.sql(
        "SELECT COALESCE(SUM(grand_total), 0) FROM `tabMaslak Invoice` WHERE status='Paid'"
    )[0][0]
    outstanding = frappe.db.sql(
        "SELECT COALESCE(SUM(balance), 0) FROM `tabMaslak Invoice` WHERE status IN ('Sent', 'Partially Paid', 'Overdue')"
    )[0][0]

    # Shipment stats
    active_shipments = frappe.db.count("Maslak Shipment", {
        "status": ["in", ["Preparing", "Quality Check", "At Warehouse", "Customs Clearance", "In Transit", "Arrived at Port", "Last Mile"]]
    })

    # Recent requests
    recent_requests = frappe.get_list(
        "Sourcing Request",
        fields=["name", "client_name", "status", "priority", "request_date", "sourcing_market"],
        order_by="creation desc",
        page_length=5,
    )

    # Requests by status
    requests_by_status = frappe.db.sql(
        "SELECT status, COUNT(*) as count FROM `tabSourcing Request` GROUP BY status ORDER BY count DESC",
        as_dict=True
    )

    # Revenue by month (last 6 months)
    revenue_by_month = frappe.db.sql("""
        SELECT DATE_FORMAT(invoice_date, '%%Y-%%m') as month,
               COALESCE(SUM(grand_total), 0) as total
        FROM `tabMaslak Invoice`
        WHERE status = 'Paid' AND invoice_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
        GROUP BY month ORDER BY month
    """, as_dict=True)

    # Top clients by revenue
    top_clients = frappe.db.sql("""
        SELECT client, client_name, COALESCE(SUM(grand_total), 0) as total_revenue,
               COUNT(*) as invoice_count
        FROM `tabMaslak Invoice` WHERE status = 'Paid'
        GROUP BY client, client_name ORDER BY total_revenue DESC LIMIT 5
    """, as_dict=True)

    return {
        "kpis": {
            "total_clients": total_clients,
            "total_requests": total_requests,
            "active_requests": active_requests,
            "total_quotations": total_quotations,
            "pending_quotations": pending_quotations,
            "total_invoices": total_invoices,
            "total_revenue": total_revenue,
            "outstanding": outstanding,
            "active_shipments": active_shipments,
        },
        "recent_requests": recent_requests,
        "requests_by_status": requests_by_status,
        "revenue_by_month": revenue_by_month,
        "top_clients": top_clients,
    }


@frappe.whitelist()
def get_client_dashboard():
    """Get client-facing dashboard data."""
    customer_name = get_client_customer_name()

    # Request stats
    request_stats = frappe.db.sql("""
        SELECT status, COUNT(*) as count
        FROM `tabSourcing Request` WHERE client=%s
        GROUP BY status
    """, customer_name, as_dict=True)

    total_requests = sum(s["count"] for s in request_stats)
    active_requests = sum(s["count"] for s in request_stats if s["status"] in ["Draft", "Sourcing", "Quoted"])

    # Invoice stats
    total_spent = frappe.db.sql(
        "SELECT COALESCE(SUM(grand_total), 0) FROM `tabMaslak Invoice` WHERE client=%s AND status='Paid'",
        customer_name
    )[0][0]
    outstanding = frappe.db.sql(
        "SELECT COALESCE(SUM(balance), 0) FROM `tabMaslak Invoice` WHERE client=%s AND status IN ('Sent', 'Partially Paid', 'Overdue')",
        customer_name
    )[0][0]

    # Active shipments
    active_shipments = frappe.db.count("Maslak Shipment", {
        "client": customer_name,
        "status": ["in", ["Preparing", "Quality Check", "At Warehouse", "Customs Clearance", "In Transit", "Arrived at Port", "Last Mile"]]
    })

    # Recent activity (last 5 items from each type)
    recent_requests = frappe.get_list(
        "Sourcing Request",
        filters={"client": customer_name},
        fields=["name", "status", "priority", "request_date", "modified"],
        order_by="modified desc",
        page_length=5,
    )

    recent_quotations = frappe.get_list(
        "Maslak Quotation",
        filters={"client": customer_name},
        fields=["name", "status", "grand_total", "validity_date", "modified"],
        order_by="modified desc",
        page_length=5,
    )

    recent_shipments = frappe.get_list(
        "Maslak Shipment",
        filters={"client": customer_name},
        fields=["name", "status", "shipping_method", "eta", "tracking_number", "modified"],
        order_by="modified desc",
        page_length=5,
    )

    return {
        "kpis": {
            "total_requests": total_requests,
            "active_requests": active_requests,
            "total_spent": total_spent,
            "outstanding": outstanding,
            "active_shipments": active_shipments,
        },
        "request_stats": request_stats,
        "recent_requests": recent_requests,
        "recent_quotations": recent_quotations,
        "recent_shipments": recent_shipments,
    }
