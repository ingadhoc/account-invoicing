from odoo import Command, api, fields, models


class AccountInvoiceTax(models.TransientModel):
    _inherit = "account.invoice.tax"

    @api.model
    def default_get(self, fields):
        # Withholding taxes have no tax line on the bill, so the base wizard does not list them.
        res = super().default_get(fields)
        move = self.env["account.move"].browse(res.get("move_id"))
        if move:
            res["tax_line_ids"] = res.get("tax_line_ids", []) + [
                Command.create({"tax_id": tax.id, "amount": amount, "new_tax": False, "amount_from_withholding": True})
                for tax, amount in move._get_withholding_amount_by_tax().items()
            ]
        return res

    def action_update_tax(self):
        """Link and unlink the withholding taxes, then let the base wizard handle the rest.

        Withholding lines are removed from the wizard before calling super, so no
        manual amount is stored or applied for them.
        """
        move = self.move_id
        withholding_lines = self.tax_line_ids.filtered("tax_id.is_withholding_tax")
        product_lines = move.invoice_line_ids.filtered(lambda l: l.display_type == "product")
        current_taxes = product_lines.tax_ids.filtered("is_withholding_tax")
        wizard_taxes = withholding_lines.tax_id
        commands = [Command.unlink(tax.id) for tax in current_taxes - wizard_taxes]
        commands += [Command.link(tax.id) for tax in wizard_taxes - current_taxes]
        if commands:
            container = {"records": move, "self": move}
            with move.with_context(check_move_validity=False)._check_balanced(container):
                with move._sync_dynamic_lines(container):
                    product_lines.write({"tax_ids": commands})
        withholding_lines.unlink()
        return super().action_update_tax()


class AccountInvoiceTaxLine(models.TransientModel):
    _inherit = "account.invoice.tax_line"

    is_withholding_tax = fields.Boolean(related="tax_id.is_withholding_tax")

    amount_from_withholding = fields.Boolean()

    @api.onchange("tax_id")
    def _onchange_tax_id_withholding(self):
        # The computed amount of a withholding is cleared if another tax is chosen.
        move = self.invoice_tax_id.move_id
        if self.tax_id.is_withholding_tax and move:
            self.amount = move._get_withholding_amount_of_new_tax(self.tax_id)
            self.amount_from_withholding = True
        elif self.amount_from_withholding:
            self.amount = 0.0
            self.amount_from_withholding = False
