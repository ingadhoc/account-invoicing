from odoo import Command
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import Form, tagged


@tagged("post_install", "-at_install")
class TestAccountInvoiceTaxWithholding(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.purchase_tax = cls.env["account.tax"].create(
            {
                "name": "VAT Purchase 21",
                "amount_type": "percent",
                "amount": 21.0,
                "type_tax_use": "purchase",
                "company_id": cls.env.company.id,
            }
        )
        cls.withholding_tax = cls.env["account.tax"].create(
            {
                "name": "Withholding 2",
                "amount_type": "percent",
                "amount": -2.0,
                "type_tax_use": "purchase",
                "is_withholding_tax": True,
                "company_id": cls.env.company.id,
            }
        )
        cls.fixed_withholding_tax = cls.env["account.tax"].create(
            {
                "name": "Fixed Withholding",
                "amount_type": "fixed",
                "amount": -5.0,
                "type_tax_use": "purchase",
                "is_withholding_tax": True,
                "company_id": cls.env.company.id,
            }
        )
        cls.fixed_tax = cls.env["account.tax"].create(
            {
                "name": "Fixed Perception",
                "amount_type": "fixed",
                "amount": 1.0,
                "type_tax_use": "purchase",
                "company_id": cls.env.company.id,
            }
        )

    def _build_bill(self, taxes):
        return self._create_invoice_one_line(move_type="in_invoice", price_unit=1000.0, tax_ids=taxes)

    def _open_wizard(self, move):
        return self.env["account.invoice.tax"].with_context(active_model="account.move", active_ids=move.ids).create({})

    def _wizard_line(self, wizard, tax):
        return wizard.tax_line_ids.filtered(lambda l: l.tax_id == tax)

    def test_reopened_wizard_lists_withholding_with_computed_amount(self):
        bill = self._build_bill(self.purchase_tax + self.withholding_tax)
        wizard = self._open_wizard(bill)
        line = self._wizard_line(wizard, self.withholding_tax)
        self.assertEqual(line.amount, 20.0)
        self.assertTrue(line.is_withholding_tax)
        self.assertFalse(line.new_tax)
        self.assertEqual(self._wizard_line(wizard, self.purchase_tax).amount, 210.0)
        self.assertFalse(self._wizard_line(wizard, self.purchase_tax).is_withholding_tax)

    def test_added_withholding_ignores_typed_amount(self):
        bill = self._build_bill(self.purchase_tax)
        wizard = self._open_wizard(bill)
        wizard.tax_line_ids = [Command.create({"tax_id": self.withholding_tax.id, "amount": 50.0})]
        wizard.action_update_tax()
        self.assertIn(self.withholding_tax, bill.invoice_line_ids.tax_ids)
        self.assertNotIn(str(self.withholding_tax.id), bill.tax_override_data or {})
        self.assertEqual(bill.withholding_total_amount_currency, 20.0)
        self.assertEqual(self._wizard_line(self._open_wizard(bill), self.withholding_tax).amount, 20.0)

    def test_removed_withholding_leaves_the_product_lines(self):
        bill = self._build_bill(self.purchase_tax + self.withholding_tax)
        wizard = self._open_wizard(bill)
        self._wizard_line(wizard, self.withholding_tax).unlink()
        wizard.action_update_tax()
        self.assertEqual(bill.invoice_line_ids.tax_ids, self.purchase_tax)
        self.assertEqual(bill.amount_tax, 210.0)
        reopened = self._open_wizard(bill)
        self.assertFalse(self._wizard_line(reopened, self.withholding_tax), reopened.tax_line_ids.mapped("tax_id.name"))
        self.assertEqual(bill.withholding_total_amount_currency, 0.0)

    def test_added_fixed_withholding_with_zero_amount_is_linked(self):
        bill = self._build_bill(self.purchase_tax)
        wizard = self._open_wizard(bill)
        wizard.tax_line_ids = [Command.create({"tax_id": self.fixed_withholding_tax.id, "amount": 0.0})]
        wizard.action_update_tax()
        self.assertIn(self.fixed_withholding_tax, bill.invoice_line_ids.tax_ids)
        self.assertFalse(bill.tax_override_data)

    def test_fixed_tax_keeps_manual_amount_next_to_withholding(self):
        bill = self._build_bill(self.purchase_tax + self.fixed_tax + self.withholding_tax)
        wizard = self._open_wizard(bill)
        self._wizard_line(wizard, self.fixed_tax).amount = 7.0
        wizard.action_update_tax()
        self.assertEqual(bill.tax_override_data, {str(self.fixed_tax.id): {"amount": 7.0, "rate": 1.0}})
        self.assertEqual(bill.withholding_total_amount_currency, 20.0)
        self.assertEqual(self._wizard_line(self._open_wizard(bill), self.withholding_tax).amount, 20.0)

    def test_refund_lists_withholding_with_positive_amount(self):
        refund = self._create_invoice_one_line(
            move_type="in_refund", price_unit=1000.0, tax_ids=self.purchase_tax + self.withholding_tax
        )
        wizard = self._open_wizard(refund)
        self.assertEqual(self._wizard_line(wizard, self.withholding_tax).amount, 20.0)
        self.assertEqual(self._wizard_line(wizard, self.purchase_tax).amount, 210.0)
        self._wizard_line(wizard, self.withholding_tax).unlink()
        wizard.action_update_tax()
        self.assertEqual(refund.invoice_line_ids.tax_ids, self.purchase_tax)

    def test_new_withholding_shows_computed_amount(self):
        bill = self._build_bill(self.purchase_tax)
        wizard_form = Form(
            self.env["account.invoice.tax"].with_context(active_model="account.move", active_ids=bill.ids)
        )
        with wizard_form.tax_line_ids.new() as line:
            line.tax_id = self.withholding_tax
            self.assertEqual(line.amount, 20.0)
            with self.assertRaises(AssertionError):
                line.amount = 50.0
        wizard_form.save().action_update_tax()
        self.assertEqual(bill.withholding_total_amount_currency, 20.0)

    def test_fixed_withholding_does_not_store_override(self):
        bill = self._build_bill(self.purchase_tax + self.fixed_withholding_tax)
        wizard = self._open_wizard(bill)
        self.assertEqual(self._wizard_line(wizard, self.fixed_withholding_tax).amount, 5.0)
        wizard.action_update_tax()
        self.assertFalse(bill.tax_override_data)
        self.assertIn(self.fixed_withholding_tax, bill.invoice_line_ids.tax_ids)

    def test_changing_withholding_to_other_tax_clears_amount(self):
        bill = self._build_bill(self.purchase_tax)
        wizard_form = Form(
            self.env["account.invoice.tax"].with_context(active_model="account.move", active_ids=bill.ids)
        )
        with wizard_form.tax_line_ids.new() as line:
            line.tax_id = self.withholding_tax
            self.assertEqual(line.amount, 20.0)
            line.tax_id = self.fixed_tax
            self.assertEqual(line.amount, 0.0)
        wizard_form.save().action_update_tax()
        self.assertNotIn(str(self.fixed_tax.id), bill.tax_override_data or {})

    def test_changing_listed_withholding_to_other_tax_clears_amount(self):
        bill = self._build_bill(self.purchase_tax + self.withholding_tax)
        wizard_form = Form(
            self.env["account.invoice.tax"].with_context(active_model="account.move", active_ids=bill.ids)
        )
        index = [line.tax_id for line in wizard_form.save().tax_line_ids].index(self.withholding_tax)
        with wizard_form.tax_line_ids.edit(index) as line:
            self.assertEqual(line.amount, 20.0)
            line.tax_id = self.fixed_tax
            self.assertEqual(line.amount, 0.0)
