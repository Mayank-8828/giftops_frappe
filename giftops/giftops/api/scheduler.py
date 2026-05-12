"""
Scheduled Tasks for GiftOps.
"""

import frappe
from frappe.utils import today, getdate, add_days


def check_delivery_deadlines():
    """
    Daily job: Flag Sales Orders where delivery deadline is approaching.
    Sends email notifications to the Sales Executive and Owner.
    """
    warning_days = 3  # Warn 3 days before deadline

    upcoming = frappe.get_all(
        "Sales Order",
        filters={
            "gift_inquiry": ["is", "set"],
            "delivery_deadline": ["between", [today(), add_days(today(), warning_days)]],
            "status": ["not in", ["Completed", "Cancelled", "Closed"]],
            "docstatus": 1,
        },
        fields=["name", "customer_name", "delivery_deadline", "owner"],
    )

    for order in upcoming:
        days_left = (getdate(order.delivery_deadline) - getdate(today())).days

        # Send notification
        frappe.sendmail(
            recipients=[order.owner],
            subject=f"⏰ GiftOps: Delivery deadline in {days_left} day(s) — {order.name}",
            message=f"""
            <h3>Delivery Deadline Alert</h3>
            <p>Sales Order <b>{order.name}</b> for <b>{order.customer_name}</b>
            has a delivery deadline on <b>{order.delivery_deadline}</b>
            ({days_left} day(s) remaining).</p>
            <p>Please ensure all packing and logistics are on track.</p>
            """,
        )
