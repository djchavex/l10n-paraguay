# Copyright 2026 KMEE
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models


class AccountFiscalPosition(models.Model):
    _inherit = "account.fiscal.position"

    def _l10n_py_ensure_iva_zero_maps(self, tax_use):
        """Map every positive-rate percent tax of ``tax_use`` to 0%.

        The XML fiscal positions cannot hard-code chart xmlids (they
        change per company and version). Filling the maps from live
        taxes keeps maquila admission/export at 0% IVA (#138).
        """
        for fp in self:
            company = fp.company_id or self.env.company
            Tax = self.env["account.tax"].with_company(company)
            domain = [
                ("company_id", "=", company.id),
                ("type_tax_use", "=", tax_use),
                ("amount_type", "=", "percent"),
            ]
            sources = Tax.search(domain + [("amount", ">", 0)])
            if not sources:
                continue
            affectation = "2" if tax_use == "sale" else "3"
            dest = Tax.search(
                domain
                + [
                    ("amount", "=", 0),
                    ("l10n_py_iva_affectation", "=", affectation),
                ],
                limit=1,
            ) or Tax.search(domain + [("amount", "=", 0)], limit=1)
            if not dest:
                continue
            TaxMap = self.env["account.fiscal.position.tax"]
            for tax in sources:
                exists = TaxMap.search(
                    [
                        ("position_id", "=", fp.id),
                        ("tax_src_id", "=", tax.id),
                    ],
                    limit=1,
                )
                if exists:
                    continue
                TaxMap.create(
                    {
                        "position_id": fp.id,
                        "tax_src_id": tax.id,
                        "tax_dest_id": dest.id,
                    }
                )
