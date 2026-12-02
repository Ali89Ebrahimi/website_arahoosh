import json

from markupsafe import Markup

from odoo import models


class Website(models.Model):
    _inherit = 'website'

    def _arh_get_courses(self, limit=None):
        """Published course products of this website, in shop order.

        A course is any sellable product in the "Courses" eCommerce category
        (or a child of it). Adding one in Sales/eCommerce is enough for it to
        show up on /courses, the homepage and the contact form.
        """
        self.ensure_one()
        categ = self.env.ref('website_arahoosh.public_category_courses', raise_if_not_found=False)
        if not categ:
            return self.env['product.template']
        domain = [
            ('sale_ok', '=', True),
            ('is_published', '=', True),
            ('public_categ_ids', 'child_of', categ.id),
        ] + self.website_domain()
        # sudo: only published, sellable products are returned, i.e. exactly
        # what /shop already shows to the visitor.
        return self.env['product.template'].sudo().search(
            domain, order='website_sequence, id', limit=limit)

    def _arh_courses_category(self):
        return self.env.ref('website_arahoosh.public_category_courses', raise_if_not_found=False)

    def _arh_courses_jsonld(self):
        """schema.org Course entries for the published courses."""
        self.ensure_one()
        base = self.get_base_url()
        org = {'@id': base + '/#org'}
        items = []
        for position, course in enumerate(self._arh_get_courses(), start=1):
            entry = {
                '@type': 'Course',
                '@id': '%s/courses#%s' % (base, course._arh_anchor()),
                'name': course.name,
                'description': course.arh_course_intro or course.description_sale or course.name,
                'url': base + course.website_url,
                'inLanguage': 'fa',
                'provider': org,
                'hasCourseInstance': {
                    '@type': 'CourseInstance',
                    'courseMode': ['onsite', 'online'],
                    'location': org,
                },
            }
            if course.arh_course_level:
                entry['educationalLevel'] = course.arh_course_level
            if course.list_price:
                entry['offers'] = {
                    '@type': 'Offer',
                    'price': course.list_price,
                    'priceCurrency': self.company_id.currency_id.name,
                    'url': base + course.website_url,
                    'category': 'Paid',
                }
            items.append({'@type': 'ListItem', 'position': position, 'item': entry})
        data = {
            '@context': 'https://schema.org',
            '@type': 'ItemList',
            'name': 'دوره‌های آموزشی آراهوش',
            'itemListElement': items,
        }
        # Escape "<" so a product name can never close the <script> tag.
        return Markup(json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))
