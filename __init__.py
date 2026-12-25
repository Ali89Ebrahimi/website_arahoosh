from . import controllers
from . import models

# Website menus, in the order they appear after "Home".
_ARH_MENUS = [
    ('/courses', 'دوره‌ها'),
    ('/about', 'درباره ما'),
    ('/location', 'آدرس'),
    ('/faq', 'سؤالات متداول'),
    ('/contact', 'تماس با ما'),
]

_ARH_HOME_TITLE = 'آموزشگاه کامپیوتر آراهوش | آموزش ICDL، پایتون و طراحی وب با مدرک فنی و حرفه‌ای'
_ARH_HOME_DESCRIPTION = (
    'آکادمی آراهوش، آموزشگاه آزاد فنی و حرفه‌ای کامپیوتر. دوره‌های ICDL، پایتون، '
    'طراحی سایت، اکسل، فتوشاپ و شبکه برای کودکان، نوجوانان و بزرگسالان با مدرک معتبر. مشاوره رایگان.'
)


def post_init_hook(env):
    """Wire the new pages into every existing website.

    Menus and the homepage SEO metadata belong to each website record, so
    they are set up here rather than through XML data that only reaches
    websites created later.
    """
    Menu = env['website.menu']
    menu_vals = []
    for website in env['website'].search([]):
        top_menu = website.menu_id
        if not top_menu:
            continue
        existing = Menu.search([('website_id', '=', website.id)])
        # Point the stock "Contact us" entry to the new page.
        existing.filtered(lambda m: m.url == '/contactus').write({'url': '/contact'})
        known_urls = set(existing.mapped('url'))
        for sequence, (url, name) in enumerate(_ARH_MENUS, start=20):
            if url not in known_urls:
                menu_vals.append({
                    'name': name,
                    'url': url,
                    'parent_id': top_menu.id,
                    'website_id': website.id,
                    'sequence': sequence,
                })
    if menu_vals:
        Menu.create(menu_vals)

    homepages = env['website.page'].search([('url', '=', '/')])
    homepages.filtered(lambda p: not p.website_meta_title).write({
        'website_meta_title': _ARH_HOME_TITLE,
        'website_meta_description': _ARH_HOME_DESCRIPTION,
    })

    if 'website.rewrite' in env:
        Rewrite = env['website.rewrite']
        if not Rewrite.search_count([('url_from', '=', '/contactus')]):
            Rewrite.create({
                'name': 'Arahoosh: /contactus to /contact',
                'url_from': '/contactus',
                'url_to': '/contact',
                'redirect_type': '301',
            })

    env['website'].search([])._arh_setup_footer()
    env['product.template']._arh_set_default_audiences()
