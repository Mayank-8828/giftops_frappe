"""
GiftOps Core API — Whitelisted methods for React frontend / Desk interactions.

Handles:
- Inquiry → Sales Order conversion
- Boss approval workflow
- Dashboard aggregation
- Packing progress updates
"""

import frappe
from frappe.utils import nowdate, flt, getdate


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# INQUIRY → SALES ORDER CONVERSION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@frappe.whitelist()
def convert_inquiry_to_sales_order(inquiry_name):
    """
    Convert a Won Gift Inquiry into an ERPNext Sales Order.

    Uses built-in Sales Order with custom fields for GiftOps tracking.
    Items from the approved Gift Option are copied as Sales Order Items.
    """
    inquiry = frappe.get_doc("Gift Inquiry", inquiry_name)

    if inquiry.inquiry_stage != "Won":
        frappe.throw("Only 'Won' inquiries can be converted to Sales Orders.")

    if inquiry.converted_to_order:
        frappe.throw(f"Already converted to: {inquiry.converted_to_order}")

    if not inquiry.approved_option:
        frappe.throw("No approved Gift Option selected.")

    option = frappe.get_doc("Gift Option", inquiry.approved_option)

    # Create Sales Order (ERPNext built-in)
    so = frappe.new_doc("Sales Order")
    so.customer = inquiry.customer
    so.delivery_date = inquiry.delivery_deadline or frappe.utils.add_days(nowdate(), 30)
    so.order_type = "Sales"
    so.company = frappe.defaults.get_defaults().get("company")

    # GiftOps custom fields on Sales Order
    so.gift_inquiry = inquiry.name
    so.gift_option = inquiry.approved_option
    so.occasion = inquiry.occasion
    so.delivery_deadline = inquiry.delivery_deadline
    so.procurement_stage = "Pending"
    so.total_units_to_pack = inquiry.quantity or 0

    # Copy items from Gift Option → Sales Order Items
    for item in option.items:
        so_item = so.append("items", {})

        # If item_code exists in Item Master, use it
        if item.item_code and frappe.db.exists("Item", item.item_code):
            so_item.item_code = item.item_code
            so_item.item_name = item.item_name
        else:
            # Create a placeholder item if it doesn't exist
            so_item.item_code = _ensure_item_exists(
                item.item_name, item.description, item.uom
            )
            so_item.item_name = item.item_name

        so_item.description = item.description or item.item_name
        so_item.qty = item.quantity
        so_item.uom = item.uom or "Nos"
        so_item.rate = flt(item.estimated_cost_per_unit)
        so_item.delivery_date = inquiry.delivery_deadline or so.delivery_date

    # Override grand total with quoted price
    so.discount_amount = 0
    so.insert(ignore_permissions=True)

    # Update the inquiry
    inquiry.converted_to_order = so.name
    inquiry.conversion_date = nowdate()
    inquiry.save(ignore_permissions=True)

    frappe.msgprint(
        f"Sales Order <b>{so.name}</b> created successfully!",
        title="Order Created",
        indicator="green",
    )
    return so.name


def _ensure_item_exists(item_name, description=None, uom=None):
    """Create Item in Item Master if it doesn't exist. Returns item_code."""
    # Check by item_name
    existing = frappe.db.get_value("Item", {"item_name": item_name}, "name")
    if existing:
        return existing

    item = frappe.new_doc("Item")
    item.item_code = frappe.scrub(item_name).replace(" ", "-")[:140]
    item.item_name = item_name
    item.item_group = "Products"  # Default group
    item.stock_uom = uom or "Nos"
    item.description = description or item_name
    item.is_stock_item = 1
    item.insert(ignore_permissions=True)
    return item.name


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# BOSS APPROVAL
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@frappe.whitelist()
def approve_procurement(sales_order_name, comments=None):
    """Boss approves the final costing on a Sales Order."""
    so = frappe.get_doc("Sales Order", sales_order_name)

    if so.procurement_stage != "Awaiting Approval":
        frappe.throw("Order is not awaiting approval.")

    so.boss_approval_status = "Approved"
    so.boss_approved_by = frappe.session.user
    so.boss_comments = comments or ""
    so.procurement_stage = "Approved"
    so.save(ignore_permissions=True)

    frappe.msgprint("Procurement approved! POs can now be raised.", indicator="green")
    return "Approved"


@frappe.whitelist()
def reject_procurement(sales_order_name, comments=None):
    """Boss rejects the costing — sends back to Procurement for re-pricing."""
    so = frappe.get_doc("Sales Order", sales_order_name)

    so.boss_approval_status = "Rejected"
    so.boss_comments = comments or ""
    so.procurement_stage = "Costing"
    so.save(ignore_permissions=True)

    frappe.msgprint("Procurement rejected. Sent back for re-costing.", indicator="orange")
    return "Rejected"


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PACKING PROGRESS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@frappe.whitelist()
def update_packing_progress(sales_order_name, packed_units):
    """Update packing progress on a Sales Order."""
    so = frappe.get_doc("Sales Order", sales_order_name)
    so.packed_units = int(packed_units)

    if so.packed_units >= (so.total_units_to_pack or 0):
        so.packing_complete = 1

    so.save(ignore_permissions=True)
    return {"packed": so.packed_units, "total": so.total_units_to_pack, "complete": so.packing_complete}


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# DASHBOARD AGGREGATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━


@frappe.whitelist()
def get_dashboard_stats(time_range="This Month"):
    """
    Return aggregated dashboard data for the GiftOps Executive Overview.
    Designed to be consumed by the React frontend.
    """
    from frappe.utils import (
        getdate, add_days, get_first_day, today,
        get_first_day_of_week,
    )

    now = getdate(today())

    # Determine date filter
    if time_range == "Today":
        from_date = now
    elif time_range == "This Week":
        from_date = get_first_day_of_week(now)
    elif time_range == "This Month":
        from_date = get_first_day(now)
    elif time_range == "This Quarter":
        from_date = add_days(now, -90)
    else:  # All Time
        from_date = getdate("2000-01-01")

    # --- Inquiry Stats ---
    inquiries = frappe.get_all(
        "Gift Inquiry",
        filters={"creation": [">=", from_date]},
        fields=["name", "inquiry_stage", "quoted_amount", "budget"],
    )

    inquiry_by_stage = {}
    for inq in inquiries:
        stage = inq.inquiry_stage
        inquiry_by_stage[stage] = inquiry_by_stage.get(stage, 0) + 1

    # --- Sales Order Stats (Gift Orders) ---
    orders = frappe.get_all(
        "Sales Order",
        filters={
            "creation": [">=", from_date],
            "gift_inquiry": ["is", "set"],
            "docstatus": ["in", [0, 1]],
        },
        fields=[
            "name", "grand_total", "status",
            "procurement_stage", "packing_complete",
        ],
    )

    order_by_status = {}
    for o in orders:
        status = o.status
        order_by_status[status] = order_by_status.get(status, 0) + 1

    # --- Financial Stats ---
    total_order_value = sum(flt(o.grand_total) for o in orders)
    advance_received = frappe.db.sql("""
        SELECT COALESCE(SUM(pe.paid_amount), 0) as total
        FROM `tabPayment Entry` pe
        WHERE pe.payment_type = 'Receive'
        AND pe.posting_date >= %s
        AND pe.docstatus = 1
    """, from_date, as_dict=True)[0].total or 0

    # --- Operational Counts (snapshot, not time-filtered) ---
    procurement_pending = frappe.db.count("Sales Order", {
        "gift_inquiry": ["is", "set"],
        "procurement_stage": ["in", ["Pending", "Costing", "Awaiting Approval"]],
        "docstatus": 1,
    })

    packing_pending = frappe.db.count("Sales Order", {
        "gift_inquiry": ["is", "set"],
        "packing_complete": 0,
        "procurement_stage": "Complete",
        "docstatus": 1,
    })

    delivery_pending = frappe.db.count("Delivery Note", {
        "gift_inquiry": ["is", "set"],
        "status": ["in", ["Draft", "To Deliver"]],
        "docstatus": ["in", [0, 1]],
    })

    return {
        "inquiry": {
            "count": len(inquiries),
            "amount": sum(flt(i.quoted_amount or i.budget) for i in inquiries),
            "by_stage": inquiry_by_stage,
        },
        "orders": {
            "count": len(orders),
            "amount": total_order_value,
            "by_status": order_by_status,
        },
        "ops": {
            "procurement_pending": procurement_pending,
            "packing_pending": packing_pending,
            "delivery_pending": delivery_pending,
        },
        "finance": {
            "advance_received": advance_received,
            "total_order_value": total_order_value,
        },
    }
