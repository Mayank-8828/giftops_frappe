import frappe
from frappe.model.document import Document
from frappe.utils import nowdate, flt


class GiftInquiry(Document):
    """Gift Inquiry — Stage 1: Sales & Planning"""

    def validate(self):
        self.calculate_profit_margin()
        self.validate_conversion_prerequisites()

    def calculate_profit_margin(self):
        """Auto-calculate profit margin if approved option and quoted amount are set."""
        if self.approved_option and self.quoted_amount:
            option = frappe.get_doc("Gift Option", self.approved_option)
            total_cost = option.total_estimated_cost or 0
            if self.quoted_amount > 0:
                self.profit_margin_pct = flt(
                    ((self.quoted_amount - total_cost) / self.quoted_amount) * 100, 2
                )

    def validate_conversion_prerequisites(self):
        """Ensure prerequisites are met before marking as Won."""
        if self.inquiry_stage == "Won":
            if not self.approved_option:
                frappe.throw(
                    "Please select an Approved Gift Option before marking as Won."
                )
            if not self.advance_payment_received or self.advance_payment_received <= 0:
                frappe.throw(
                    "Advance payment must be received before marking inquiry as Won."
                )

    @frappe.whitelist()
    def convert_to_order(self):
        """Convert a Won inquiry into a Gift Order."""
        if self.inquiry_stage != "Won":
            frappe.throw("Only 'Won' inquiries can be converted to orders.")

        if self.converted_to_order:
            frappe.throw(
                f"This inquiry has already been converted to {self.converted_to_order}"
            )

        # Get the approved option with items
        option = frappe.get_doc("Gift Option", self.approved_option)

        # Create Gift Order
        order = frappe.new_doc("Gift Order")
        order.gift_inquiry = self.name
        order.inquiry_number = self.name
        order.customer = self.customer
        order.customer_name = self.customer_name
        order.contact_person = self.contact_person
        order.phone = self.phone
        order.email = self.email
        order.total_order_value = self.quoted_amount
        order.advance_payment_received = self.advance_payment_received or 0
        order.balance_payment_due = flt(self.quoted_amount) - flt(
            self.advance_payment_received
        )

        # Copy items from approved option
        for item in option.items:
            order.append(
                "order_items",
                {
                    "item_name": item.item_name,
                    "description": item.description,
                    "quantity": item.quantity,
                    "estimated_cost_per_unit": item.estimated_cost_per_unit,
                    "supplier": item.supplier,
                    "supplier_name": item.supplier_name,
                    "order_status": "Pending",
                },
            )

        order.insert(ignore_permissions=True)

        # Update inquiry with conversion reference
        self.converted_to_order = order.name
        self.conversion_date = nowdate()
        self.save(ignore_permissions=True)

        frappe.msgprint(
            f"Gift Order <b>{order.name}</b> created successfully!",
            title="Order Created",
            indicator="green",
        )

        return order.name
