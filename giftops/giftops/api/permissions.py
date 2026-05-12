"""
Permission helpers for GiftOps DocTypes.
Sales Executives can only see their own inquiries.
"""

import frappe


def gift_inquiry_query_conditions(user):
    """Row-level security: Sales Executives only see their own inquiries."""
    if not user:
        user = frappe.session.user

    if "System Manager" in frappe.get_roles(user):
        return ""  # Full access

    if "Sales Executive" in frappe.get_roles(user):
        return f"(`tabGift Inquiry`.sales_person = '{user}' OR `tabGift Inquiry`.owner = '{user}')"

    # All other roles: read access controlled by DocType permissions
    return ""


def gift_inquiry_has_permission(doc, ptype, user):
    """Document-level permission check."""
    if not user:
        user = frappe.session.user

    if "System Manager" in frappe.get_roles(user):
        return True

    if "Sales Executive" in frappe.get_roles(user):
        if doc.sales_person == user or doc.owner == user:
            return True

    # Allow read for other roles that have DocType-level read permission
    if ptype == "read":
        return True

    return False
