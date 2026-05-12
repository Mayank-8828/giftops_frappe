import frappe
from frappe.model.document import Document
from frappe.utils import flt


class GiftOption(Document):
    """A single gift proposal option linked to a Gift Inquiry."""

    def validate(self):
        self.calculate_totals()

    def calculate_totals(self):
        """Sum item costs and compute profit margin."""
        total_cost = 0
        for item in self.items:
            item.estimated_total_cost = flt(item.estimated_cost_per_unit) * flt(item.quantity)
            total_cost += item.estimated_total_cost

        self.total_estimated_cost = flt(total_cost)

        if self.quoted_price and self.quoted_price > 0:
            self.profit_amount = flt(self.quoted_price) - flt(self.total_estimated_cost)
            self.profit_margin = flt(
                (self.profit_amount / self.quoted_price) * 100, 2
            )
        else:
            self.profit_amount = 0
            self.profit_margin = 0
