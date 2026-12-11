# Copyright 2026 Tiago Chaves
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).


def migrate(cr, version):
    """Clear colliding SET department codes before the XML swap.

    Canindeyú/Pte. Hayes/Boquerón/Alto Paraguay used codes 15-18 in the
    wrong order. unique(l10n_py_code, country_id) would fail if the XML
    assigned 18 while another row still holds 18.

    Also drop the city SET-code unique constraint: several Asunción
    neighbourhoods share SIFEN city code 1.
    """
    cr.execute(
        """
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'res_country_state'::regclass
          AND contype = 'u'
          AND conname LIKE '%%l10n_py_code%%'
        """
    )
    for (conname,) in cr.fetchall():
        cr.execute(f'ALTER TABLE res_country_state DROP CONSTRAINT IF EXISTS "{conname}"')
    cr.execute(
        """
        UPDATE res_country_state SET l10n_py_code = NULL
        WHERE country_id = (SELECT id FROM res_country WHERE code = 'PY')
          AND l10n_py_code IN (15, 16, 17, 18)
        """
    )
    cr.execute(
        """
        SELECT conname FROM pg_constraint
        WHERE conrelid = 'res_city'::regclass
          AND contype = 'u'
          AND conname LIKE '%%l10n_py_code%%'
        """
    )
    for (conname,) in cr.fetchall():
        cr.execute(f'ALTER TABLE res_city DROP CONSTRAINT IF EXISTS "{conname}"')
