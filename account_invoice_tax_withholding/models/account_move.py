from collections import defaultdict

from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _get_withholding_amount_by_tax(self):
        """Return the withholding amount of each tax set on the product lines.

        Same computation as ``_compute_withholding_total_amount``, split by tax.
        Only the withholding taxes set directly on the lines are returned: they
        are the ones the wizard can link and unlink.
        """
        self.ensure_one()
        AccountTax = self.env["account.tax"]
        amounts = defaultdict(float)
        for line in self.invoice_line_ids.filtered(lambda l: l.display_type == "product"):
            withholding_taxes = line.tax_ids.filtered("is_withholding_tax")
            if not withholding_taxes:
                continue
            base_line = AccountTax._prepare_base_line_for_taxes_computation(
                line,
                price_unit=line.price_unit,
                quantity=line.quantity,
                currency_id=self.currency_id,
                calculate_withholding_taxes=True,
            )
            AccountTax._add_tax_details_in_base_line(base_line, self.company_id)
            AccountTax._round_base_lines_tax_details([base_line], self.company_id)
            for tax_data in base_line["tax_details"]["taxes_data"]:
                if tax_data["tax"] in withholding_taxes:
                    amounts[tax_data["tax"]] += tax_data["tax_amount_currency"]
        return {tax: self.currency_id.round(-amount) for tax, amount in amounts.items()}

    def _get_withholding_amount_of_new_tax(self, tax):
        """Return the amount of withholding ``tax`` if it is linked to every product line, as the wizard does."""
        self.ensure_one()
        AccountTax = self.env["account.tax"]
        amount = 0.0
        for line in self.invoice_line_ids.filtered(lambda l: l.display_type == "product"):
            base_line = AccountTax._prepare_base_line_for_taxes_computation(
                line,
                tax_ids=line.tax_ids | tax,
                price_unit=line.price_unit,
                quantity=line.quantity,
                currency_id=self.currency_id,
                calculate_withholding_taxes=True,
            )
            AccountTax._add_tax_details_in_base_line(base_line, self.company_id)
            AccountTax._round_base_lines_tax_details([base_line], self.company_id)
            for tax_data in base_line["tax_details"]["taxes_data"]:
                if tax_data["tax"] == tax:
                    amount += tax_data["tax_amount_currency"]
        return self.currency_id.round(-amount)
