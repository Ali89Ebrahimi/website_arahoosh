import re

from psycopg2.extras import Json

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Bring website copies (made by the builder) up to the new templates."""
    if not version:
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['ir.ui.view'].flush_model()
    # The shop views were redesigned: website copies take the new version.
    cr.execute("""
        UPDATE ir_ui_view AS c SET arch_prev = c.arch_db ->> 'en_US', arch_db = g.arch_db
          FROM ir_model_data d JOIN ir_ui_view g ON g.id = d.res_id
         WHERE d.module = 'website_arahoosh' AND d.model = 'ir.ui.view'
           AND d.name IN ('arh_shop_hero', 'arh_shop_products', 'arh_shop_product')
           AND c.key = 'website_arahoosh.' || d.name AND c.website_id IS NOT NULL
    """)
    # Home page copies keep their edits; only the course cards are replaced.
    card = re.compile(r'<article[^>]*class="o_arh_flip".*?</article>', re.S)
    cr.execute("SELECT id, arch_db FROM ir_ui_view WHERE key IN ('website_arahoosh.homepage', 'website.homepage') AND website_id IS NOT NULL")
    for view_id, arch in cr.fetchall():
        new = {lang: card.sub('<t t-call="website_arahoosh.arh_course_card" course="course"/>', text)
               for lang, text in arch.items()}
        cr.execute("UPDATE ir_ui_view SET arch_db = %s WHERE id = %s", [Json(new), view_id])
    # Odoo 20 renamed blog.post.post_date: fix any homepage view still using it.
    cr.execute("""
        UPDATE ir_ui_view
           SET arch_db = replace(arch_db::text, 'post.post_date',
                                 '(post.published_date or post.create_date)')::jsonb
         WHERE key IN ('website_arahoosh.homepage', 'website.homepage')
           AND arch_db::text LIKE '%post.post_date%'
    """)
    env['ir.ui.view'].invalidate_model()
    env.transaction.invalidate_ormcache('templates')
