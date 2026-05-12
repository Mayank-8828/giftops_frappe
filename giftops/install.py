"""
GiftOps Setup — Runs on app install.
Creates custom fields, roles, and seed data.
"""

import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields
from giftops.giftops.custom_fields import CUSTOM_FIELDS


def after_install():
    """Called after bench install-app giftops."""
    create_roles()
    create_custom_fields(CUSTOM_FIELDS, update=True)
    frappe.db.commit()
    print("✅ GiftOps installed successfully!")
    print("   - Custom roles created")
    print("   - Custom fields added to Sales Order, Purchase Order, Delivery Note, Quality Inspection")


def create_roles():
    """Create GiftOps-specific roles if they don't exist."""
    roles = [
        "Sales Executive",
        "Gifting Artist",
        "Procurement Manager",
        "Warehouse Manager",
        "Packing Team",
        "Delivery Team",
        "Finance Manager",
    ]
    for role_name in roles:
        if not frappe.db.exists("Role", role_name):
            role = frappe.new_doc("Role")
            role.role_name = role_name
            role.desk_access = 1
            role.insert(ignore_permissions=True)
            print(f"   Created role: {role_name}")
