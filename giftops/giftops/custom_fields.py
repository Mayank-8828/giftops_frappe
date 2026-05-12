"""
Custom Fields to be added to built-in ERPNext DocTypes.
These are installed via fixtures when the app is installed.
"""

CUSTOM_FIELDS = {
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # SALES ORDER — Used as "Gift Order" (Stages 2-5)
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    "Sales Order": [
        # --- GiftOps Section ---
        {
            "fieldname": "giftops_section",
            "fieldtype": "Section Break",
            "label": "GiftOps Details",
            "insert_after": "amended_from",
            "collapsible": 0
        },
        {
            "fieldname": "gift_inquiry",
            "fieldtype": "Link",
            "label": "Gift Inquiry",
            "options": "Gift Inquiry",
            "insert_after": "giftops_section",
            "read_only": 1,
            "in_standard_filter": 1,
            "description": "The inquiry this order was created from"
        },
        {
            "fieldname": "gift_option",
            "fieldtype": "Link",
            "label": "Gift Option",
            "options": "Gift Option",
            "insert_after": "gift_inquiry",
            "read_only": 1
        },
        {
            "fieldname": "giftops_col1",
            "fieldtype": "Column Break",
            "insert_after": "gift_option"
        },
        {
            "fieldname": "occasion",
            "fieldtype": "Select",
            "label": "Occasion",
            "options": "\nDiwali\nNew Year\nChristmas\nHoli\nEmployee Anniversary\nClient Appreciation\nWelcome Kit\nFarewell\nCustom",
            "insert_after": "giftops_col1",
            "in_standard_filter": 1
        },
        {
            "fieldname": "delivery_deadline",
            "fieldtype": "Date",
            "label": "Delivery Deadline",
            "insert_after": "occasion"
        },

        # --- Procurement Approval Section ---
        {
            "fieldname": "procurement_section",
            "fieldtype": "Section Break",
            "label": "Procurement & Boss Approval",
            "insert_after": "delivery_deadline",
            "collapsible": 1
        },
        {
            "fieldname": "procurement_stage",
            "fieldtype": "Select",
            "label": "Procurement Stage",
            "options": "Pending\nCosting\nAwaiting Approval\nApproved\nOrdering\nComplete",
            "default": "Pending",
            "insert_after": "procurement_section",
            "in_standard_filter": 1
        },
        {
            "fieldname": "final_costing_confirmed",
            "fieldtype": "Check",
            "label": "Final Costing Confirmed",
            "insert_after": "procurement_stage",
            "default": "0"
        },
        {
            "fieldname": "final_total_cost",
            "fieldtype": "Currency",
            "label": "Final Total Cost (Re-priced)",
            "insert_after": "final_costing_confirmed"
        },
        {
            "fieldname": "procurement_col1",
            "fieldtype": "Column Break",
            "insert_after": "final_total_cost"
        },
        {
            "fieldname": "boss_approval_status",
            "fieldtype": "Select",
            "label": "Boss Approval",
            "options": "\nPending\nApproved\nRejected",
            "insert_after": "procurement_col1",
            "in_standard_filter": 1
        },
        {
            "fieldname": "boss_approved_by",
            "fieldtype": "Link",
            "label": "Approved By",
            "options": "User",
            "insert_after": "boss_approval_status",
            "read_only": 1
        },
        {
            "fieldname": "boss_comments",
            "fieldtype": "Small Text",
            "label": "Approval Comments",
            "insert_after": "boss_approved_by"
        },

        # --- Packing Section ---
        {
            "fieldname": "packing_section",
            "fieldtype": "Section Break",
            "label": "Packing",
            "insert_after": "boss_comments",
            "collapsible": 1
        },
        {
            "fieldname": "packing_instructions",
            "fieldtype": "Text Editor",
            "label": "Packing Instructions",
            "insert_after": "packing_section",
            "description": "Detailed instructions for the packing team"
        },
        {
            "fieldname": "packing_guide_images",
            "fieldtype": "Attach Image",
            "label": "Packing Guide Image",
            "insert_after": "packing_instructions"
        },
        {
            "fieldname": "packing_col1",
            "fieldtype": "Column Break",
            "insert_after": "packing_guide_images"
        },
        {
            "fieldname": "total_units_to_pack",
            "fieldtype": "Int",
            "label": "Total Units to Pack",
            "insert_after": "packing_col1"
        },
        {
            "fieldname": "packed_units",
            "fieldtype": "Int",
            "label": "Packed Units",
            "insert_after": "total_units_to_pack",
            "default": "0"
        },
        {
            "fieldname": "packing_complete",
            "fieldtype": "Check",
            "label": "Packing Complete",
            "insert_after": "packed_units",
            "default": "0",
            "read_only": 1
        }
    ],

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # PURCHASE ORDER — Link back to Gift Inquiry / Sales Order
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    "Purchase Order": [
        {
            "fieldname": "gift_inquiry",
            "fieldtype": "Link",
            "label": "Gift Inquiry",
            "options": "Gift Inquiry",
            "insert_after": "amended_from",
            "in_standard_filter": 1,
            "read_only": 1
        }
    ],

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # DELIVERY NOTE — Link to Gift Inquiry
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    "Delivery Note": [
        {
            "fieldname": "gift_inquiry",
            "fieldtype": "Link",
            "label": "Gift Inquiry",
            "options": "Gift Inquiry",
            "insert_after": "amended_from",
            "in_standard_filter": 1,
            "read_only": 1
        }
    ],

    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    # QUALITY INSPECTION — Link to Gift Inquiry
    # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    "Quality Inspection": [
        {
            "fieldname": "gift_inquiry",
            "fieldtype": "Link",
            "label": "Gift Inquiry",
            "options": "Gift Inquiry",
            "insert_after": "amended_from",
            "in_standard_filter": 1,
            "read_only": 1
        }
    ]
}
