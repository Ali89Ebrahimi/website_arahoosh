import re

from psycopg2.extras import Json

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    if not version:
        return
    # Website copies of the removed comment form would break blog posts.
    cr.execute("DELETE FROM ir_ui_view WHERE key = 'website_arahoosh.arh_blog_comments' AND website_id IS NOT NULL")
    # Website copies of the course page: move editable fields off <dd>.
    dd = re.compile(r'<dd (t-field="[^"]+")[^>]*?/>')
    cr.execute("SELECT id, arch_db FROM ir_ui_view WHERE key = 'website_arahoosh.arh_shop_product' AND website_id IS NOT NULL")
    for view_id, arch in cr.fetchall():
        new = {lang: dd.sub(r'<dd><span \1/></dd>', text) for lang, text in arch.items()}
        cr.execute("UPDATE ir_ui_view SET arch_db = %s WHERE id = %s", [Json(new), view_id])
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['ir.ui.view'].invalidate_model()
    env.transaction.invalidate_ormcache('templates')
