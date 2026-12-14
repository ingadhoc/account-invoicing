##############################################################################
# For copyright and license notices, see __manifest__.py file in module root
# directory
##############################################################################
from datetime import timedelta
from unittest.mock import patch

from odoo import Command, fields
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestFormConfirmation(AccountTestInvoicingCommon):
    def _wizard_as_action_post_builds_it(self, moves):
        """action_post opens the wizard with create({'move_ids': ...}) when a bill has an
        abnormal warning, so move_ids never goes through default_get."""
        return self.env["validate.account.move"].create({"move_ids": [Command.set(moves.ids)]})

    def test_confirm_now_posts_a_future_dated_bill(self):
        future = fields.Date.context_today(self.env.user) + timedelta(days=10)
        bill = self._create_invoice_one_line(move_type="in_invoice", invoice_date=future, price_unit=100.0, tax_ids=[])
        bill.auto_post = "no"

        wizard = self._wizard_as_action_post_builds_it(bill)
        self.assertEqual(wizard.count_inv, 1)

        with patch.object(self.env.cr, "commit", self.env.flush_all):
            wizard.validate_move_confirm()

        self.assertEqual(bill.state, "posted")
        self.assertEqual(bill.auto_post, "no")
