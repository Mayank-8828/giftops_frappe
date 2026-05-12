app_name = "giftops"
app_title = "GiftOps"
app_publisher = "Mayank"
app_description = "Corporate Gifting Operations Management — End-to-end lifecycle from inquiry to delivery"
app_email = "admin@giftos.com"
app_license = "MIT"
app_version = "0.1.0"

# Required Apps
required_apps = ["frappe", "erpnext"]

# --- After Install ---
after_install = "giftops.install.after_install"

# --- DocType Events ---
doc_events = {
    "Customer": {
        "after_insert": "giftops.giftops.api.hooks.on_customer_created"
    }
}

# --- Scheduled Tasks ---
scheduler_events = {
    "daily": [
        "giftops.giftops.api.scheduler.check_delivery_deadlines"
    ]
}

# --- Fixtures ---
# Export custom fields so they auto-install on bench install-app
fixtures = [
    {
        "doctype": "Custom Field",
        "filters": [["module", "=", "GiftOps"]]
    },
    {
        "doctype": "Role",
        "filters": [["name", "in", [
            "Sales Executive",
            "Gifting Artist",
            "Procurement Manager",
            "Warehouse Manager",
            "Packing Team",
            "Delivery Team",
            "Finance Manager"
        ]]]
    }
]

# --- Permission Query Conditions ---
permission_query_conditions = {
    "Gift Inquiry": "giftops.giftops.api.permissions.gift_inquiry_query_conditions",
}

has_permission = {
    "Gift Inquiry": "giftops.giftops.api.permissions.gift_inquiry_has_permission",
}

# --- Override WhiteListed Methods (expose to API) ---
# All @frappe.whitelist() in giftops.giftops.api.inquiry are auto-exposed

# --- Website Route Rules (for embedded React SPA) ---
# website_route_rules = [
#     {"from_route": "/giftops/<path:app_path>", "to_route": "giftops"},
# ]
