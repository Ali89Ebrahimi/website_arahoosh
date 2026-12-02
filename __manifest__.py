{
    'name': 'Arahoosh Academy Website',
    'version': '1.1.0',
    'category': 'Website/Website',
    'summary': 'Arahoosh pages, courses sold through eCommerce with online payment, CRM lead capture',
    'description': """
Persian (RTL) website pages for Arahoosh Academy, a fani-va-herfei computer
school: SEO metadata and structured data, editable in the website builder,
and a contact form that creates CRM leads tagged by audience and course.
Courses are eCommerce products (category "دوره‌های آموزشی"): adding one in
Sales makes it appear on /shop, /courses, the homepage and the contact form,
and it can be bought and paid online.
""",
    'author': 'Arahoosh Academy',
    'depends': ['website', 'crm', 'utm', 'sale_management', 'website_sale'],
    'data': [
        'data/crm_tag_data.xml',
        'data/product_data.xml',
        'views/product_views.xml',
        'views/homepage_templates.xml',
        'views/website_pages_templates.xml',
        'views/shop_templates.xml',
        'data/website_page_data.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'website_arahoosh/static/src/fonts/fonts.scss',
            'website_arahoosh/static/src/pages/pages.scss',
            'website_arahoosh/static/src/site/site.scss',
            'website_arahoosh/static/src/audience_switch/audience_switch.js',
            'website_arahoosh/static/src/open_hours/open_hours.js',
            'website_arahoosh/static/src/lead_form/lead_form.js',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'license': 'LGPL-3',
}
