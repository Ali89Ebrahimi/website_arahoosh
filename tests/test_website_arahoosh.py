import json
import re
from datetime import datetime

from odoo.tests import HttpCase

from odoo.addons.base.tests.common import BaseCommon

_JSONLD_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)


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


    def _create_course(self, **values):
        return self.env['product.template'].create({
            'name': 'Unanchored Course',
            'type': 'service',
            'sale_ok': True,
            'is_published': True,
            'public_categ_ids': [(4, self.env.ref('website_arahoosh.public_category_courses').id)],
            **values,
        })

    def test_course_without_anchor_reaches_the_lead(self):
        course = self._create_course()
        self._submit(courses=[course._arh_anchor()])
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertIn('دوره: Unanchored Course', lead.tag_ids.mapped('name'))

    def test_course_id_outside_the_category_is_ignored(self):
        product = self._create_course(name='Not A Course', public_categ_ids=False)
        self._submit(courses=['course-%d' % product.id])
        lead = self.Lead.search([('contact_name', '=', 'Sara Mohammadi')])
        self.assertNotIn('Not A Course', str(lead.description))


class TestArahooshWebsite(BaseCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.website = cls.env.ref('website.default_website')

    def test_jalali_dates(self):
        jalali = self.website._arh_jalali
        self.assertEqual(jalali(datetime(2026, 3, 21, 12)), '۱ فروردین ۱۴۰۵')
        self.assertEqual(jalali(datetime(2025, 3, 21, 12)), '۱ فروردین ۱۴۰۴')
        self.assertEqual(jalali(datetime(2024, 3, 20, 12)), '۱ فروردین ۱۴۰۳')
        self.assertEqual(jalali(datetime(2025, 3, 20, 12)), '۳۰ اسفند ۱۴۰۳')
        # 21:00 UTC is already the next day in Tehran.
        self.assertEqual(jalali(datetime(2026, 3, 20, 21)), '۱ فروردین ۱۴۰۵')

    def test_contact_prefill(self):
        python = self.env.ref('website_arahoosh.product_course_python')
        prefill = self.website._arh_contact_prefill
        self.assertEqual(prefill({'who': 'teen', 'course': 'python'}),
                         {'who': 'teen', 'courses': ['python'], 'message': ''})
        self.assertEqual(prefill({'subject': python.name})['courses'], ['python'])
        self.assertEqual(prefill({'who': 'nobody', 'subject': 'Robotics'}),
                         {'who': '', 'courses': [], 'message': 'درباره: Robotics'})
        self.assertEqual(len(prefill({'subject': 'x' * 500})['message']), 200)

    def test_audience_groups(self):
        icdl = self.env.ref('website_arahoosh.product_course_icdl')
        icdl.write({'arh_for_kid': False, 'arh_for_teen': False, 'arh_for_adult': False})
        self.assertEqual(icdl._arh_groups(), 'kid teen adult')
        icdl.arh_for_adult = True
        self.env['product.template']._arh_set_default_audiences()
        self.assertEqual(icdl._arh_groups(), 'adult', "an owner's choice is kept")

    def test_footer_setup(self):
        View = self.env['ir.ui.view'].with_context(website_id=self.website.id, active_test=False)

        def site_view(key):
            return View.search(
                [('key', '=', key), ('website_id', 'in', (False, self.website.id))]).filter_duplicate()

        site_view('website.template_footer_descriptive').active = True
        site_view('website.footer_custom').active = False
        self.website._arh_setup_footer()
        self.assertTrue(site_view('website.footer_custom').active)
        self.assertFalse(site_view('website.template_footer_descriptive').active)
        count = View.search_count([('key', 'like', 'footer')])
        self.website._arh_setup_footer()
        self.assertEqual(View.search_count([('key', 'like', 'footer')]), count)

    def test_faq_structured_data_follows_edits(self):
        view = self.env.ref('website_arahoosh.faq')
        question = self.website._arh_faq_jsonld()[0]['name']
        view.with_context(website_id=self.website.id).write(
            {'arch': view.arch.replace(question, 'Edited in the builder', 1)})
        self.assertEqual(self.website._arh_faq_jsonld()[0]['name'], 'Edited in the builder')


class TestArahooshPages(HttpCase):

    def _jsonld_nodes(self, html):
        nodes = []
        for block in _JSONLD_RE.findall(html):
            data = json.loads(block)
            nodes += data.get('@graph', [data]) if isinstance(data, dict) else data
        return nodes

    def test_pages_render(self):
        for url in ('/', '/courses', '/about', '/location', '/faq', '/contact'):
            response = self.url_open(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertIn('o_arh_page', response.text, url)
            self.assertEqual(response.text.count('<h1'), 1, url)
            self.assertEqual(response.text.count('s_arh_footer'), 2, url)
            types = [node.get('@type') for node in self._jsonld_nodes(response.text)]
            self.assertEqual(sum('Organization' in str(kind) for kind in types), 1, url)
            self.assertEqual('FAQPage' in types, url == '/faq', url)

    def test_courses_are_dynamic(self):
        course = self.env['product.template'].create({
            'name': 'Dynamic Course XYZ',
            # The home page lists the first eight courses only.
            'website_sequence': 1,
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
        self.assertIn('s_arh_footer', response.text)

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
