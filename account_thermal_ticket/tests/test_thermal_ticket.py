import io
from unittest.mock import patch

from odoo import Command, fields
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.tests import tagged
from odoo.tools.binary import BinaryBytes
from PIL import Image

from ..models.account_move_line import AccountMoveLine

REPORT = "account_thermal_ticket.report_thermal_invoice_html"


def _png(color):
    output = io.BytesIO()
    Image.new("RGB", (4, 4), color).save(output, format="PNG")
    return output.getvalue()


@tagged("post_install", "-at_install")
class TestThermalTicket(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.tax = cls.env["account.tax"].create(
            {
                "name": "VAT 21",
                "amount_type": "percent",
                "amount": 21.0,
                "type_tax_use": "sale",
                "company_id": cls.env.company.id,
            }
        )
        cls.invoice = cls.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": cls.partner_a.id,
                "invoice_date": fields.Date.today(),
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Thermal product",
                            "quantity": 2.0,
                            "price_unit": 100.0,
                            "discount": 10.0,
                            "tax_ids": [Command.set(cls.tax.ids)],
                        }
                    )
                ],
            }
        )
        cls.line = cls.invoice.invoice_line_ids

    def test_report_name_default(self):
        self.assertEqual(self.invoice._get_thermal_receipt_report_name(), REPORT)

    def test_print_action(self):
        action = self.invoice.action_print_thermal_receipt()
        self.assertEqual(action["type"], "ir.actions.client")
        self.assertEqual(action["tag"], "thermal_print")
        self.assertEqual(action["context"]["report_name"], REPORT)
        self.assertEqual(action["context"]["invoice_id"], self.invoice.id)

    def test_report_has_no_binding(self):
        report = self.env.ref("account_thermal_ticket.action_report_thermal_invoice_html")
        self.assertFalse(report.binding_model_id)

    def _base_prices(self, include_taxes):
        # Call the base implementation: localization modules installed in the
        # same database override `_thermal_line_prices` and would answer instead.
        with patch.object(type(self.invoice), "_thermal_prices_include_taxes", return_value=include_taxes):
            return AccountMoveLine._thermal_line_prices(self.line)

    def test_line_prices_net(self):
        prices = self._base_prices(False)
        self.assertEqual(prices["price_unit"], 100.0)
        self.assertEqual(prices["amount"], self.line.price_subtotal)
        self.assertAlmostEqual(prices["discount"], 10.0)

    def test_line_prices_tax_included(self):
        prices = self._base_prices(True)
        self.assertAlmostEqual(prices["amount"], self.line.price_total)
        self.assertAlmostEqual(prices["price_unit"] * 2.0 * 0.9, self.line.price_total)
        self.assertAlmostEqual(prices["discount"], 10.0)

    def test_line_prices_tax_included_zero_quantity(self):
        self.line.quantity = 0.0
        self.assertEqual(self._base_prices(True)["price_unit"], 0.0)

    def test_header_partner_is_company(self):
        self.assertEqual(self.invoice._get_thermal_header_partner(), self.invoice.company_id.partner_id)

    def test_show_company_default(self):
        self.assertTrue(self.env.company.thermal_ticket_show_company)

    def test_current_time_format(self):
        value = self.invoice.get_current_time_formatted()
        self.assertRegex(value, r"^\d{2}:\d{2}$")

    def _header_logo_with_issuer(self, image):
        issuer = self.env["res.partner"].create({"name": "Branch", "image_1920": BinaryBytes(image)})
        with patch.object(type(self.invoice), "_get_thermal_header_partner", return_value=issuer):
            return issuer, self.invoice._get_thermal_header_logo()

    def test_header_logo_of_issuer(self):
        issuer, logo = self._header_logo_with_issuer(_png("red"))
        self.assertEqual(logo.content, issuer.image_1920.content)

    def test_header_logo_skips_issuer_placeholder(self):
        company_partner = self.invoice.company_id.partner_id
        company_partner.image_1920 = BinaryBytes(_png("blue"))
        __, logo = self._header_logo_with_issuer(self.env["res.company"]._get_logo().content)
        self.assertEqual(logo.content, company_partner.image_1920.content)
