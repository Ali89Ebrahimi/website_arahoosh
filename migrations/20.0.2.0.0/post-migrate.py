import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)

# Views whose website copies (made by the website builder) take the new design.
_VIEWS = (
    'homepage', 'courses', 'about', 'location', 'faq', 'contact', 'contact_thanks',
    'arh_site_footer', 'arh_shop_hero', 'arh_shop_products', 'arh_shop_product', 'arh_header_cta',
)


def migrate(cr, version):
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    View = env['ir.ui.view']
    View.flush_model()
    # SQL: all languages of arch_db must be copied at once, without copy-on-write.
    cr.execute("""
        UPDATE ir_ui_view AS site_view
           SET arch_prev = site_view.arch_db ->> 'en_US',
               arch_db = generic.arch_db,
               arch_updated = FALSE,
               write_date = now() AT TIME ZONE 'UTC'
          FROM ir_model_data AS data
          JOIN ir_ui_view AS generic ON generic.id = data.res_id
         WHERE data.module = 'website_arahoosh'
           AND data.model = 'ir.ui.view'
           AND data.name IN %s
           AND site_view.key = 'website_arahoosh.' || data.name
           AND site_view.website_id IS NOT NULL
     RETURNING site_view.id, site_view.key, site_view.website_id
    """, [_VIEWS])
    for view_id, key, website_id in cr.fetchall():
        _logger.info("Arahoosh: replaced website copy %s (id %s, website %s)", key, view_id, website_id)
    View.invalidate_model()
    env.transaction.invalidate_ormcache('templates')

    env['product.template']._arh_set_default_audiences()
    env['website'].search([])._arh_setup_footer()
