from odoo.tests import HttpCase

from odoo.addons.base.tests.common import BaseCommon


class TestArahooshLead(BaseCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Lead = cls.env['crm.lead'].sudo()

    def _submit(self, **values):
        data = {
            'name': 'Sara Mohammadi',
            'phone': '۰۹۱۲۱۲۳۴۵۶۷',
            'who': 'parent',
            'courses': ['python', 'kids', 'not_a_course'],
            'mode': 'online',
            'time': 'evening',
            'message': 'My son is 11.',
        }
        data.update(values)
        return self.Lead._arh_create_from_website(data)

    def test_valid_submission_creates_tagged_lead(self):
        self.assertEqual(self._submit(), {'ok': True})
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertEqual(len(lead), 1)
        self.assertIn('09121234567', lead.phone.replace(' ', '').replace('+98', '0'))
        expected_tags = (
            self.env.ref('website_arahoosh.crm_tag_course_python')
            | self.env.ref('website_arahoosh.crm_tag_course_kids')
            | self.env.ref('website_arahoosh.crm_tag_who_parent')
            | self.env.ref('website_arahoosh.crm_tag_mode_online')
        )
        self.assertEqual(lead.tag_ids, expected_tags)
        self.assertEqual(lead.source_id, self.env.ref('website_arahoosh.utm_source_website_arahoosh'))

    def test_invalid_phone_is_rejected(self):
        self.assertEqual(self._submit(phone='12345'), {'ok': False, 'error': 'phone'})
        self.assertFalse(self.Lead.search([('contact_name', '=', 'Sara Mohammadi')]))

    def test_missing_name_is_rejected(self):
        self.assertEqual(self._submit(name='   '), {'ok': False, 'error': 'name'})

    def test_honeypot_stores_nothing(self):
        self.assertEqual(self._submit(website_hp='http://spam.example'), {'ok': True})
        self.assertFalse(self.Lead.search([('contact_name', '=', 'Sara Mohammadi')]))

    def test_new_course_product_gets_a_tag(self):
        course = self.env['product.template'].create({
            'name': 'Unity Game Dev',
            'type': 'service',
            'sale_ok': True,
            'is_published': True,
            'arh_course_slug': 'unity',
            'public_categ_ids': [(4, self.env.ref('website_arahoosh.public_category_courses').id)],
        })
        self.assertTrue(course.arh_is_course)
        self._submit(courses=['unity'])
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertIn('دوره: Unity Game Dev', lead.tag_ids.mapped('name'))

    def test_unpublished_course_is_ignored(self):
        python = self.env.ref('website_arahoosh.product_course_python')
        python.is_published = False
        self._submit(courses=['python'])
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertNotIn(self.env.ref('website_arahoosh.crm_tag_course_python'), lead.tag_ids)

    def test_message_is_escaped(self):
        self._submit(message='<script>alert(1)</script>')
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertNotIn('<script>', str(lead.description))


class TestArahooshPages(HttpCase):

    def test_pages_render(self):
        for url in ('/', '/courses', '/about', '/location', '/faq', '/contact'):
            response = self.url_open(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertIn('o_arh_root', response.text, url)

    def test_courses_are_dynamic(self):
        course = self.env['product.template'].create({
            'name': 'Dynamic Course XYZ',
            'type': 'service',
            'sale_ok': True,
            'is_published': True,
            'public_categ_ids': [(4, self.env.ref('website_arahoosh.public_category_courses').id)],
        })
        for url in ('/', '/courses', '/contact', '/shop'):
            response = self.url_open(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertIn('Dynamic Course XYZ', response.text, url)
        self.assertIn(course.website_url, self.url_open('/courses').text)

    def test_course_product_page(self):
        python = self.env.ref('website_arahoosh.product_course_python')
        response = self.url_open(python.website_url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('o_arh_course_extra', response.text)
        self.assertIn('o_arh_ftr', response.text)

    def test_public_json_submission(self):
        result = self.make_jsonrpc_request('/arahoosh/lead', {
            'name': 'Public Visitor',
            'phone': '09351234567',
            'who': 'teen',
            'courses': ['web'],
        })
        self.assertEqual(result, {'ok': True})
        lead = self.env['crm.lead'].search([('contact_name', '=', 'Public Visitor')])
        self.assertEqual(len(lead), 1)
