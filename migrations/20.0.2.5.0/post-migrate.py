import re

from psycopg2.extras import Json

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Website copies of the course page: the FAQ question must not be a span."""
    if not version:
        return
    question = re.compile(r'<span (t-field="faq\.question")[^>]*?/>')
    cr.execute("SELECT id, arch_db FROM ir_ui_view WHERE key = 'website_arahoosh.arh_shop_product' AND website_id IS NOT NULL")
    for view_id, arch in cr.fetchall():
        new = {lang: question.sub(r'<div class="o_arh_faq_q" \1/>', text) for lang, text in arch.items()}
        cr.execute("UPDATE ir_ui_view SET arch_db = %s WHERE id = %s", [Json(new), view_id])
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['ir.ui.view'].invalidate_model()
    env.transaction.invalidate_ormcache('templates')
