from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """The shop views changed: website copies made by the builder take the
    new version. Their previous content stays in arch_prev."""
    if not version:
        return
    cr.execute("""
        UPDATE ir_ui_view AS c SET arch_prev = c.arch_db ->> 'en_US', arch_db = g.arch_db
          FROM ir_model_data d JOIN ir_ui_view g ON g.id = d.res_id
         WHERE d.module = 'website_arahoosh' AND d.model = 'ir.ui.view'
           AND d.name IN ('arh_shop_hero', 'arh_shop_products', 'arh_shop_product')
           AND c.key = 'website_arahoosh.' || d.name AND c.website_id IS NOT NULL
    """)
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['ir.ui.view'].invalidate_model()
    env.transaction.invalidate_ormcache('templates')
