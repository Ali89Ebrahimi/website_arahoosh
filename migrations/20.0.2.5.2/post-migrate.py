import re

from psycopg2.extras import Json

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Website copies: an uploaded product image wins over the artwork."""
    if not version:
        return
    card = re.compile(r'<div class="o_arh_face_art">.*?</div>', re.S)
    cr.execute("""SELECT id, key, arch_db FROM ir_ui_view WHERE website_id IS NOT NULL
                   AND key IN ('website_arahoosh.arh_course_card', 'website_arahoosh.arh_shop_product')""")
    for view_id, key, arch in cr.fetchall():
        if key.endswith('card'):
            new = {lang: card.sub(lambda m: '<div class="o_arh_face_art"><img t-if="course.image_128" class="o_arh_face_photo" loading="lazy" t-att-src="website.image_url(course, \'image_512\')" t-att-alt="course.name"/><t t-else="" t-call="website_arahoosh.arh_course_art" art_slug="course._arh_art_key()" art_badge="course._arh_badge()"/></div>', text) for lang, text in arch.items()}
        else:
            new = {lang: text if 'product.arh_is_course and product._arh_art_key() and not product.image_128' in text else text.replace('product.arh_is_course and product._arh_art_key()', 'product.arh_is_course and product._arh_art_key() and not product.image_128')
                   for lang, text in arch.items()}
        cr.execute("UPDATE ir_ui_view SET arch_db = %s WHERE id = %s", [Json(new), view_id])
    env = api.Environment(cr, SUPERUSER_ID, {})
    env['ir.ui.view'].invalidate_model()
    env.transaction.invalidate_ormcache('templates')
