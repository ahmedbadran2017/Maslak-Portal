"""Install hook: Create custom fields, roles, and DocTypes for Maslak Portal."""
import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields


def after_install():
    _create_roles()
    _create_custom_fields()
    _create_doctypes()


def after_migrate():
    _create_custom_fields()
    _create_doctypes()


def _create_roles():
    """Create portal roles."""
    roles = [
        {"role_name": "Maslak Admin", "desk_access": 1},
        {"role_name": "Maslak Account Manager", "desk_access": 1},
        {"role_name": "Maslak Client", "desk_access": 0},
    ]
    for role_data in roles:
        if not frappe.db.exists("Role", role_data["role_name"]):
            frappe.get_doc({
                "doctype": "Role",
                **role_data,
            }).insert(ignore_permissions=True)
            print(f"Role '{role_data['role_name']}' created")
    frappe.db.commit()


def _create_custom_fields():
    """Create custom fields on Customer doctype for Maslak client management."""
    custom_fields = {
        "Customer": [
            {
                "fieldname": "custom_maslak_section",
                "label": "Maslak Group Settings",
                "fieldtype": "Section Break",
                "insert_after": "customer_name",
                "collapsible": 1,
            },
            {
                "fieldname": "custom_maslak_client_type",
                "label": "Client Type",
                "fieldtype": "Select",
                "options": "\nRetailer\nWholesaler\nBrand Owner\nDistributor\nManufacturer",
                "insert_after": "custom_maslak_section",
            },
            {
                "fieldname": "custom_sourcing_markets",
                "label": "Sourcing Markets",
                "fieldtype": "Select",
                "options": "\nTurkey\nMorocco\nBoth\nChina\nAll",
                "insert_after": "custom_maslak_client_type",
            },
            {
                "fieldname": "custom_commission_model",
                "label": "Commission Model",
                "fieldtype": "Select",
                "options": "\nFixed Percentage\nPer-Item Fee\nFlat Per Shipment\nCustom",
                "insert_after": "custom_sourcing_markets",
            },
            {
                "fieldname": "custom_commission_rate",
                "label": "Commission Rate (%)",
                "fieldtype": "Float",
                "insert_after": "custom_commission_model",
                "description": "Percentage or fixed amount based on commission model",
            },
            {
                "fieldname": "custom_column_break_maslak",
                "fieldtype": "Column Break",
                "insert_after": "custom_commission_rate",
            },
            {
                "fieldname": "custom_account_manager",
                "label": "Account Manager",
                "fieldtype": "Link",
                "options": "User",
                "insert_after": "custom_column_break_maslak",
            },
            {
                "fieldname": "custom_agreement_document",
                "label": "Agreement Document",
                "fieldtype": "Attach",
                "insert_after": "custom_account_manager",
            },
            {
                "fieldname": "custom_portal_access",
                "label": "Portal Access",
                "fieldtype": "Select",
                "options": "Disabled\nEnabled",
                "default": "Disabled",
                "insert_after": "custom_agreement_document",
            },
            {
                "fieldname": "custom_preferred_categories",
                "label": "Preferred Categories",
                "fieldtype": "Small Text",
                "insert_after": "custom_portal_access",
                "description": "Textiles, Cosmetics, Food, Building Materials, etc.",
            },
            {
                "fieldname": "custom_portal_password_set",
                "label": "Portal Password Set",
                "fieldtype": "Check",
                "insert_after": "custom_preferred_categories",
                "hidden": 1,
            },
        ],
    }
    create_custom_fields(custom_fields, update=False)
    frappe.db.commit()
    print("Maslak custom fields created successfully")


def _create_doctypes():
    """Create custom DocTypes for Maslak Portal."""

    # ─── Sourcing Request Item (child table) ───
    if not frappe.db.exists("DocType", "Sourcing Request Item"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Sourcing Request Item",
            "module": "Maslak Portal",
            "istable": 1,
            "editable_grid": 1,
            "fields": [
                {"fieldname": "item_description", "label": "Item Description", "fieldtype": "Data", "in_list_view": 1, "reqd": 1, "columns": 3},
                {"fieldname": "category", "label": "Category", "fieldtype": "Select", "options": "\nTextiles & Fashion\nCosmetics & Beauty\nHome & Furniture\nFood & FMCG\nBuilding Materials\nIndustrial & Machinery\nOther", "in_list_view": 1, "columns": 2},
                {"fieldname": "quantity", "label": "Quantity", "fieldtype": "Float", "in_list_view": 1, "columns": 1},
                {"fieldname": "unit", "label": "Unit", "fieldtype": "Data", "in_list_view": 1, "default": "PCS", "columns": 1},
                {"fieldname": "target_price", "label": "Target Price (USD)", "fieldtype": "Currency", "in_list_view": 1, "columns": 1},
                {"fieldname": "specifications", "label": "Specifications", "fieldtype": "Small Text"},
                {"fieldname": "reference_image", "label": "Reference Image", "fieldtype": "Attach Image"},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
            ],
        }).insert(ignore_permissions=True)
        print("DocType 'Sourcing Request Item' created")

    # ─── Sourcing Request ───
    if not frappe.db.exists("DocType", "Sourcing Request"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Sourcing Request",
            "module": "Maslak Portal",
            "autoname": "naming_series:",
            "naming_series": "MSK-RFQ-.YYYY.-.#####",
            "fields": [
                {"fieldname": "naming_series", "label": "Series", "fieldtype": "Select", "options": "MSK-RFQ-.YYYY.-.#####", "default": "MSK-RFQ-.YYYY.-.#####", "hidden": 1},
                {"fieldname": "client", "label": "Client", "fieldtype": "Link", "options": "Customer", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "client_name", "label": "Client Name", "fieldtype": "Data", "fetch_from": "client.customer_name", "read_only": 1},
                {"fieldname": "account_manager", "label": "Account Manager", "fieldtype": "Link", "options": "User", "in_list_view": 1},
                {"fieldname": "column_break_1", "fieldtype": "Column Break"},
                {"fieldname": "request_date", "label": "Request Date", "fieldtype": "Date", "default": "Today", "reqd": 1},
                {"fieldname": "priority", "label": "Priority", "fieldtype": "Select", "options": "Normal\nUrgent\nCritical", "default": "Normal", "in_list_view": 1},
                {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "Draft\nSourcing\nQuoted\nApproved\nOrdered\nClosed\nCancelled", "default": "Draft", "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "sourcing_market", "label": "Sourcing Market", "fieldtype": "Select", "options": "\nTurkey\nMorocco\nChina", "in_standard_filter": 1},

                {"fieldname": "section_items", "label": "Items", "fieldtype": "Section Break"},
                {"fieldname": "items", "label": "Items", "fieldtype": "Table", "options": "Sourcing Request Item", "reqd": 1},

                {"fieldname": "section_details", "label": "Additional Details", "fieldtype": "Section Break"},
                {"fieldname": "target_budget", "label": "Target Budget (USD)", "fieldtype": "Currency"},
                {"fieldname": "target_delivery_date", "label": "Target Delivery Date", "fieldtype": "Date"},
                {"fieldname": "column_break_2", "fieldtype": "Column Break"},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Text Editor"},
                {"fieldname": "attachments_section", "label": "Attachments", "fieldtype": "Section Break"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1, "submit": 0},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
                {"role": "Maslak Client", "read": 1, "write": 0, "create": 0},
            ],
            "sort_field": "modified",
            "sort_order": "DESC",
            "track_changes": 1,
        }).insert(ignore_permissions=True)
        print("DocType 'Sourcing Request' created")

    # ─── Maslak Quotation Item (child table) ───
    if not frappe.db.exists("DocType", "Maslak Quotation Item"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Maslak Quotation Item",
            "module": "Maslak Portal",
            "istable": 1,
            "editable_grid": 1,
            "fields": [
                {"fieldname": "item_description", "label": "Item Description", "fieldtype": "Data", "in_list_view": 1, "reqd": 1, "columns": 2},
                {"fieldname": "supplier", "label": "Supplier", "fieldtype": "Link", "options": "Supplier", "in_list_view": 1, "columns": 2},
                {"fieldname": "supplier_name", "label": "Supplier Name", "fieldtype": "Data", "fetch_from": "supplier.supplier_name", "read_only": 1},
                {"fieldname": "quantity", "label": "Qty", "fieldtype": "Float", "in_list_view": 1, "reqd": 1, "columns": 1},
                {"fieldname": "unit_price", "label": "Unit Price (USD)", "fieldtype": "Currency", "in_list_view": 1, "reqd": 1, "columns": 1},
                {"fieldname": "total_price", "label": "Total (USD)", "fieldtype": "Currency", "in_list_view": 1, "read_only": 1, "columns": 1},
                {"fieldname": "supplier_lead_time", "label": "Lead Time (days)", "fieldtype": "Int"},
                {"fieldname": "moq", "label": "MOQ", "fieldtype": "Float"},
                {"fieldname": "sample_available", "label": "Sample Available", "fieldtype": "Check"},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
            ],
        }).insert(ignore_permissions=True)
        print("DocType 'Maslak Quotation Item' created")

    # ─── Maslak Quotation ───
    if not frappe.db.exists("DocType", "Maslak Quotation"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Maslak Quotation",
            "module": "Maslak Portal",
            "autoname": "naming_series:",
            "naming_series": "MSK-QTN-.YYYY.-.#####",
            "fields": [
                {"fieldname": "naming_series", "label": "Series", "fieldtype": "Select", "options": "MSK-QTN-.YYYY.-.#####", "default": "MSK-QTN-.YYYY.-.#####", "hidden": 1},
                {"fieldname": "sourcing_request", "label": "Sourcing Request", "fieldtype": "Link", "options": "Sourcing Request", "reqd": 1, "in_list_view": 1},
                {"fieldname": "client", "label": "Client", "fieldtype": "Link", "options": "Customer", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "client_name", "label": "Client Name", "fieldtype": "Data", "fetch_from": "client.customer_name", "read_only": 1},
                {"fieldname": "column_break_1", "fieldtype": "Column Break"},
                {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "Draft\nSent\nUnder Review\nApproved\nRevised\nRejected", "default": "Draft", "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "revision_number", "label": "Revision", "fieldtype": "Int", "default": "1", "read_only": 1},
                {"fieldname": "validity_date", "label": "Valid Until", "fieldtype": "Date"},

                {"fieldname": "section_items", "label": "Quotation Items", "fieldtype": "Section Break"},
                {"fieldname": "items", "label": "Items", "fieldtype": "Table", "options": "Maslak Quotation Item", "reqd": 1},

                {"fieldname": "section_totals", "label": "Totals", "fieldtype": "Section Break"},
                {"fieldname": "subtotal", "label": "Subtotal (USD)", "fieldtype": "Currency", "read_only": 1},
                {"fieldname": "commission_rate", "label": "Commission Rate (%)", "fieldtype": "Float"},
                {"fieldname": "commission_amount", "label": "Commission (USD)", "fieldtype": "Currency", "read_only": 1},
                {"fieldname": "column_break_totals", "fieldtype": "Column Break"},
                {"fieldname": "shipping_estimate", "label": "Shipping Estimate (USD)", "fieldtype": "Currency"},
                {"fieldname": "grand_total", "label": "Grand Total (USD)", "fieldtype": "Currency", "read_only": 1, "bold": 1},

                {"fieldname": "section_approval", "label": "Client Response", "fieldtype": "Section Break"},
                {"fieldname": "client_feedback", "label": "Client Feedback", "fieldtype": "Text"},
                {"fieldname": "approved_by", "label": "Approved By", "fieldtype": "Data", "read_only": 1},
                {"fieldname": "approved_date", "label": "Approved Date", "fieldtype": "Datetime", "read_only": 1},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
                {"role": "Maslak Client", "read": 1, "write": 0, "create": 0},
            ],
            "sort_field": "modified",
            "sort_order": "DESC",
            "track_changes": 1,
        }).insert(ignore_permissions=True)
        print("DocType 'Maslak Quotation' created")

    # ─── Maslak Invoice Item (child table) ───
    if not frappe.db.exists("DocType", "Maslak Invoice Item"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Maslak Invoice Item",
            "module": "Maslak Portal",
            "istable": 1,
            "editable_grid": 1,
            "fields": [
                {"fieldname": "item_description", "label": "Item Description", "fieldtype": "Data", "in_list_view": 1, "reqd": 1, "columns": 3},
                {"fieldname": "quantity", "label": "Qty", "fieldtype": "Float", "in_list_view": 1, "reqd": 1, "columns": 1},
                {"fieldname": "unit_price", "label": "Unit Price (USD)", "fieldtype": "Currency", "in_list_view": 1, "reqd": 1, "columns": 1},
                {"fieldname": "total_price", "label": "Total (USD)", "fieldtype": "Currency", "in_list_view": 1, "read_only": 1, "columns": 1},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
            ],
        }).insert(ignore_permissions=True)
        print("DocType 'Maslak Invoice Item' created")

    # ─── Maslak Invoice ───
    if not frappe.db.exists("DocType", "Maslak Invoice"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Maslak Invoice",
            "module": "Maslak Portal",
            "autoname": "naming_series:",
            "naming_series": "MSK-INV-.YYYY.-.#####",
            "fields": [
                {"fieldname": "naming_series", "label": "Series", "fieldtype": "Select", "options": "MSK-INV-.YYYY.-.#####", "default": "MSK-INV-.YYYY.-.#####", "hidden": 1},
                {"fieldname": "quotation", "label": "Quotation", "fieldtype": "Link", "options": "Maslak Quotation", "in_list_view": 1},
                {"fieldname": "client", "label": "Client", "fieldtype": "Link", "options": "Customer", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "client_name", "label": "Client Name", "fieldtype": "Data", "fetch_from": "client.customer_name", "read_only": 1},
                {"fieldname": "column_break_1", "fieldtype": "Column Break"},
                {"fieldname": "invoice_date", "label": "Invoice Date", "fieldtype": "Date", "default": "Today", "reqd": 1},
                {"fieldname": "due_date", "label": "Due Date", "fieldtype": "Date"},
                {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "Draft\nSent\nPartially Paid\nPaid\nOverdue\nCancelled", "default": "Draft", "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "invoice_type", "label": "Invoice Type", "fieldtype": "Select", "options": "Proforma\nCommercial\nCommission", "default": "Proforma", "in_standard_filter": 1},

                {"fieldname": "section_items", "label": "Invoice Items", "fieldtype": "Section Break"},
                {"fieldname": "items", "label": "Items", "fieldtype": "Table", "options": "Maslak Invoice Item", "reqd": 1},

                {"fieldname": "section_totals", "label": "Totals", "fieldtype": "Section Break"},
                {"fieldname": "subtotal", "label": "Subtotal (USD)", "fieldtype": "Currency", "read_only": 1},
                {"fieldname": "commission", "label": "Commission (USD)", "fieldtype": "Currency"},
                {"fieldname": "shipping_cost", "label": "Shipping Cost (USD)", "fieldtype": "Currency"},
                {"fieldname": "column_break_totals", "fieldtype": "Column Break"},
                {"fieldname": "customs_fees", "label": "Customs Fees (USD)", "fieldtype": "Currency"},
                {"fieldname": "grand_total", "label": "Grand Total (USD)", "fieldtype": "Currency", "read_only": 1, "bold": 1},

                {"fieldname": "section_payment", "label": "Payment Details", "fieldtype": "Section Break"},
                {"fieldname": "payment_method", "label": "Payment Method", "fieldtype": "Select", "options": "\nWire Transfer\nLC (Letter of Credit)\nWestern Union\nCash\nOther"},
                {"fieldname": "payment_reference", "label": "Payment Reference", "fieldtype": "Data"},
                {"fieldname": "column_break_payment", "fieldtype": "Column Break"},
                {"fieldname": "paid_amount", "label": "Paid Amount (USD)", "fieldtype": "Currency"},
                {"fieldname": "balance", "label": "Balance (USD)", "fieldtype": "Currency", "read_only": 1},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
                {"role": "Maslak Client", "read": 1, "write": 0, "create": 0},
            ],
            "sort_field": "modified",
            "sort_order": "DESC",
            "track_changes": 1,
        }).insert(ignore_permissions=True)
        print("DocType 'Maslak Invoice' created")

    # ─── Shipment Status Log (child table) ───
    if not frappe.db.exists("DocType", "Shipment Status Log"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Shipment Status Log",
            "module": "Maslak Portal",
            "istable": 1,
            "editable_grid": 1,
            "fields": [
                {"fieldname": "date", "label": "Date", "fieldtype": "Datetime", "in_list_view": 1, "default": "Now", "columns": 2},
                {"fieldname": "status", "label": "Status", "fieldtype": "Data", "in_list_view": 1, "reqd": 1, "columns": 2},
                {"fieldname": "location", "label": "Location", "fieldtype": "Data", "in_list_view": 1, "columns": 2},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text", "in_list_view": 1, "columns": 2},
                {"fieldname": "updated_by", "label": "Updated By", "fieldtype": "Link", "options": "User", "default": "__user"},
                {"fieldname": "photo", "label": "Photo", "fieldtype": "Attach Image"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
            ],
        }).insert(ignore_permissions=True)
        print("DocType 'Shipment Status Log' created")

    # ─── Shipment Document (child table) ───
    if not frappe.db.exists("DocType", "Shipment Document"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Shipment Document",
            "module": "Maslak Portal",
            "istable": 1,
            "editable_grid": 1,
            "fields": [
                {"fieldname": "document_type", "label": "Document Type", "fieldtype": "Select", "options": "Packing List\nBill of Lading\nCertificate of Origin\nCommercial Invoice\nCustoms Declaration\nInspection Report\nOther", "in_list_view": 1, "reqd": 1, "columns": 3},
                {"fieldname": "document_file", "label": "File", "fieldtype": "Attach", "in_list_view": 1, "columns": 3},
                {"fieldname": "notes", "label": "Notes", "fieldtype": "Small Text", "in_list_view": 1, "columns": 3},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
            ],
        }).insert(ignore_permissions=True)
        print("DocType 'Shipment Document' created")

    # ─── Maslak Shipment ───
    if not frappe.db.exists("DocType", "Maslak Shipment"):
        frappe.get_doc({
            "doctype": "DocType",
            "name": "Maslak Shipment",
            "module": "Maslak Portal",
            "autoname": "naming_series:",
            "naming_series": "MSK-SHP-.YYYY.-.#####",
            "fields": [
                {"fieldname": "naming_series", "label": "Series", "fieldtype": "Select", "options": "MSK-SHP-.YYYY.-.#####", "default": "MSK-SHP-.YYYY.-.#####", "hidden": 1},
                {"fieldname": "invoice", "label": "Invoice", "fieldtype": "Link", "options": "Maslak Invoice", "in_list_view": 1},
                {"fieldname": "client", "label": "Client", "fieldtype": "Link", "options": "Customer", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "client_name", "label": "Client Name", "fieldtype": "Data", "fetch_from": "client.customer_name", "read_only": 1},
                {"fieldname": "column_break_1", "fieldtype": "Column Break"},
                {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "Preparing\nQuality Check\nAt Warehouse\nCustoms Clearance\nIn Transit\nArrived at Port\nLast Mile\nDelivered\nCancelled", "default": "Preparing", "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "shipping_method", "label": "Shipping Method", "fieldtype": "Select", "options": "\nSea\nAir\nLand\nCourier", "in_standard_filter": 1},

                {"fieldname": "section_tracking", "label": "Tracking Info", "fieldtype": "Section Break"},
                {"fieldname": "carrier", "label": "Carrier", "fieldtype": "Data"},
                {"fieldname": "tracking_number", "label": "Tracking Number", "fieldtype": "Data"},
                {"fieldname": "container_number", "label": "Container Number", "fieldtype": "Data"},
                {"fieldname": "bl_number", "label": "Bill of Lading #", "fieldtype": "Data"},
                {"fieldname": "column_break_tracking", "fieldtype": "Column Break"},
                {"fieldname": "origin_port", "label": "Origin Port", "fieldtype": "Data"},
                {"fieldname": "destination_port", "label": "Destination Port", "fieldtype": "Data"},

                {"fieldname": "section_dates", "label": "Dates", "fieldtype": "Section Break"},
                {"fieldname": "etd", "label": "Estimated Departure", "fieldtype": "Date"},
                {"fieldname": "eta", "label": "Estimated Arrival", "fieldtype": "Date"},
                {"fieldname": "column_break_dates", "fieldtype": "Column Break"},
                {"fieldname": "actual_departure", "label": "Actual Departure", "fieldtype": "Date"},
                {"fieldname": "actual_arrival", "label": "Actual Arrival", "fieldtype": "Date"},

                {"fieldname": "section_cargo", "label": "Cargo Details", "fieldtype": "Section Break"},
                {"fieldname": "weight_kg", "label": "Weight (kg)", "fieldtype": "Float"},
                {"fieldname": "cbm", "label": "Volume (CBM)", "fieldtype": "Float"},
                {"fieldname": "packages_count", "label": "Number of Packages", "fieldtype": "Int"},

                {"fieldname": "section_documents", "label": "Documents", "fieldtype": "Section Break"},
                {"fieldname": "documents", "label": "Shipping Documents", "fieldtype": "Table", "options": "Shipment Document"},

                {"fieldname": "section_status_log", "label": "Status History", "fieldtype": "Section Break"},
                {"fieldname": "status_updates", "label": "Status Updates", "fieldtype": "Table", "options": "Shipment Status Log"},
            ],
            "permissions": [
                {"role": "System Manager", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Admin", "read": 1, "write": 1, "create": 1, "delete": 1},
                {"role": "Maslak Account Manager", "read": 1, "write": 1, "create": 1},
                {"role": "Maslak Client", "read": 1, "write": 0, "create": 0},
            ],
            "sort_field": "modified",
            "sort_order": "DESC",
            "track_changes": 1,
        }).insert(ignore_permissions=True)
        print("DocType 'Maslak Shipment' created")

    frappe.db.commit()
    print("All Maslak Portal DocTypes created successfully")
