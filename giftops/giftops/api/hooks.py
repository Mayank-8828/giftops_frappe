"""
Hook event handlers for built-in ERPNext DocTypes.
"""

import frappe


def on_customer_created(doc, method):
    """Optional: Auto-tag new customers or trigger notifications."""
    pass
