from odoo import Command
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "l10n_py")
class TestF023PygFallback(TransactionCase):
    """PYG invoices without a rate must not transmit F023 = 0."""

    def test_pyg_without_rate_uses_total_operacion(self):
        tax_group = self.env["account.tax.group"].create(
            {"name": "Exento F023", "country_id": self.env.ref("base.py").id}
        )
        tax = self.env["account.tax"].create(
            {
                "name": "Exento F023",
                "amount": 0,
                "amount_type": "percent",
                "type_tax_use": "sale",
                "tax_group_id": tax_group.id,
                "l10n_py_iva_affectation": "3",
            }
        )
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.env["res.partner"].create({"name": "F023"}).id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Item",
                            "quantity": 1,
                            "price_unit": 150000,
                            "tax_ids": [Command.set(tax.ids)],
                        }
                    )
                ],
            }
        )
        invoice.l10n_py_exchange_rate = 0
        self.assertFalse(invoice.l10n_py_amount_total_pyg)
        data = invoice._prepare_edi_document_data()
        self.assertEqual(
            data["totales"]["totalPYG"],
            data["totales"]["totalOperacion"],
        )
        self.assertEqual(data["totales"]["totalPYG"], 150000)

    def test_foreign_currency_with_rate_uses_converted_total(self):
        usd = self.env.ref("base.USD")
        invoice = self.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": self.env["res.partner"].create({"name": "F023 USD"}).id,
                "currency_id": usd.id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "name": "Item",
                            "quantity": 1,
                            "price_unit": 100,
                        }
                    )
                ],
            }
        )
        invoice.l10n_py_exchange_rate = 7300
        invoice.invalidate_recordset(["l10n_py_amount_total_pyg"])
        data = invoice._prepare_edi_document_data()
        self.assertEqual(data["totales"]["totalPYG"], invoice.l10n_py_amount_total_pyg)
        self.assertGreater(data["totales"]["totalPYG"], 0)
