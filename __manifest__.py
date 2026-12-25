{
    'name': 'Arahoosh Academy Website',
    'version': '2.5.1',
    'category': 'Website/Website',
    'summary': 'Arahoosh pages, courses sold through eCommerce with online payment, CRM lead capture',
    'description': """
Persian (RTL) website for Arahoosh Academy, a fani-va-herfei computer school:
pages editable in the website builder, one shared footer, structured data, and
a contact form that creates CRM leads tagged by audience and course.
Courses are eCommerce products (category "دوره‌های آموزشی"): adding one in
Sales makes it appear on /shop, /courses, the homepage and the contact form,
and it can be bought and paid online.
""",
    'author': 'Arahoosh Academy',
    'depends': ['website', 'crm', 'utm', 'sale_management', 'website_sale', 'website_blog'],
    'data': [
        'security/ir.access.csv',
        'data/crm_tag_data.xml',
        'data/course_faq_data.xml',
        'data/product_data.xml',
        'views/product_views.xml',
        'views/layout_templates.xml',
        'views/homepage_templates.xml',
        'views/website_pages_templates.xml',
        'views/shop_templates.xml',
        'views/header_footer_templates.xml',
        'views/content_views.xml',
        'data/website_page_data.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'website_arahoosh/static/src/fonts/fonts.scss',
            'website_arahoosh/static/src/pages/pages.scss',
            'website_arahoosh/static/src/site/site.scss',
            'website_arahoosh/static/src/design/design.css',
            'website_arahoosh/static/src/design/odoo.css',
            'website_arahoosh/static/src/design/header.css',
            'website_arahoosh/static/src/design/fixes.css',
            'website_arahoosh/static/src/design/smooth.js',
            'website_arahoosh/static/src/audience_switch/audience_switch.js',
            'website_arahoosh/static/src/open_hours/open_hours.js',
            'website_arahoosh/static/src/lead_form/lead_form.js',
            'website_arahoosh/static/src/design/*.js',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'license': 'LGPL-3',
}
