import logging
from datetime import timezone
from zoneinfo import ZoneInfo

from lxml import etree
from markupsafe import Markup

from odoo import fields, models
from odoo.exceptions import UserError
from odoo.tools.json import scriptsafe

from .crm_lead import _ARH_WHO

_logger = logging.getLogger(__name__)

_ARH_FA_DIGITS = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
_ARH_JALALI_MONTHS = (
    'فروردین', 'اردیبهشت', 'خرداد', 'تیر', 'مرداد', 'شهریور',
    'مهر', 'آبان', 'آذر', 'دی', 'بهمن', 'اسفند',
)
_ARH_CRUMBS = {
    'courses': ('دوره‌ها', '/courses'),
    'about': ('درباره ما', '/about'),
    'location': ('آدرس', '/location'),
    'faq': ('سؤالات متداول', '/faq'),
    'contact': ('تماس', '/contact'),
}


def _arh_gregorian_to_jalali(year, month, day):
    """Gregorian date to (year, month, day) in the Persian calendar (jdf algorithm)."""
    days_before_month = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334)
    leap_year = year + 1 if month > 2 else year
    days = (355666 + 365 * year + (leap_year + 3) // 4 - (leap_year + 99) // 100
            + (leap_year + 399) // 400 + day + days_before_month[month - 1])
    jalali_year = -1595 + 33 * (days // 12053)
    days %= 12053
    jalali_year += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jalali_year += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        return jalali_year, 1 + days // 31, 1 + days % 31
    return jalali_year, 7 + (days - 186) // 30, 1 + (days - 186) % 30


def _arh_text(node):
    return ' '.join(''.join(node.itertext()).split())


class Website(models.Model):
    _inherit = 'website'

    arh_enamad_code = fields.Text(string="Enamad embed code", default='''<a referrerpolicy="origin" target="_blank" href="https://trustseal.enamad.ir/?id=8078194&amp;Code=3jrHrmIgNOjfS2Q6cM0Vduub1MnqjAcm"><img referrerpolicy="origin" src="https://trustseal.enamad.ir/logo.aspx?id=8078194&amp;Code=3jrHrmIgNOjfS2Q6cM0Vduub1MnqjAcm" alt="لوگو نماد اعتماد" style="cursor:pointer" code="3jrHrmIgNOjfS2Q6cM0Vduub1MnqjAcm" loading="lazy"></a>''')

    arh_phone = fields.Char("Phone", default='09913059242')
    arh_brand_name = fields.Char("Brand name", default='آراهوش')
    arh_slogan = fields.Char("Slogan", default='آموزش · رشد · آگاهی')
    arh_header_cta_text = fields.Char("Header button text", default='مشاوره رایگان')
    arh_header_cta_url = fields.Char("Header button link", default='/contact')
    arh_shop_title = fields.Char("Shop title", default='جست‌وجو و انتخاب دوره کامپیوتر')
    arh_shop_lead = fields.Text("Shop introduction", default='نام مهارت را به فارسی یا انگلیسی بنویسید. برای مثال با جست‌وجوی Word، دوره ICDL را می‌بینید که نامه‌نگاری یکی از بخش‌های آن است.')
    arh_title_about = fields.Char("Course page: about title", default='درباره این دوره')
    arh_title_syllabus = fields.Char("Course page: syllabus title", default='سرفصل‌ها')
    arh_title_faq = fields.Char("Course page: FAQ title", default='پیش از ثبت‌نام')
    arh_title_related = fields.Char("Course page: related title", default='دوره‌های مرتبط')

    def _arh_tel(self):
        digits = self.env['crm.lead']._arh_normalize_phone(self.arh_phone)
        return 'tel:+98' + digits[1:] if digits.startswith('0') else 'tel:' + digits

    arh_lead_email = fields.Char(
        string="Contact form email",
        help="New contact requests are emailed here. Empty: the company email.")
    arh_lead_user_id = fields.Many2one(
        'res.users', string="Contact form notifications", domain=[('share', '=', False)],
        help="Gets an Odoo notification and a to-do. Empty: the administrator.")

    def _arh_enamad_html(self):
        # Raw on purpose: only website administrators can write this field.
        return Markup(self.arh_enamad_code or '')

    def _arh_related_courses(self, product):
        self.ensure_one()
        others = self._arh_get_courses().filtered(lambda c: c.id != product.id)
        return others.sorted(lambda c: c._arh_category() != product._arh_category())[:4]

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

    # ------------------------------------------------------------
    # Template helpers
    # ------------------------------------------------------------

    def _arh_fa_digits(self, value):
        return str(value).translate(_ARH_FA_DIGITS)

    def _arh_jalali(self, dt):
        """Tehran date of a UTC datetime, written in the Persian calendar."""
        if not dt:
            return ''
        local = dt.replace(tzinfo=timezone.utc).astimezone(ZoneInfo('Asia/Tehran'))
        year, month, day = _arh_gregorian_to_jalali(local.year, local.month, local.day)
        return self._arh_fa_digits('%d %s %d' % (day, _ARH_JALALI_MONTHS[month - 1], year))

    def _arh_latest_posts(self, limit=3):
        self.ensure_one()
        # website_blog is optional.
        if 'blog.post' not in self.env:
            return []
        # Scheduled posts stay unpublished until their date (publish_on).
        domain = [('is_published', '=', True)] + self.website_domain()
        return self.env['blog.post'].search(
            domain, order='published_date desc nulls last, id desc', limit=limit)

    def _arh_contact_prefill(self, params):
        """Initial state of the contact form from ?who=, ?course= and ?subject=.

        ``subject`` is what eCommerce adds to its "contact us" links.
        """
        self.ensure_one()
        who, anchor, subject = (
            value.strip() if isinstance(value, str) else ''
            for value in (params.get('who'), params.get('course'), params.get('subject'))
        )
        courses = self._arh_get_courses()
        chosen = [course._arh_anchor() for course in courses if course._arh_anchor() == anchor]
        message = ''
        if subject:
            match = courses.filtered(lambda c: c.name.strip().casefold() == subject.casefold())[:1]
            if match:
                chosen.append(match._arh_anchor())
            else:
                message = ('درباره: %s' % subject)[:200]
        return {'who': who if who in _ARH_WHO else '', 'courses': chosen, 'message': message}

    # ------------------------------------------------------------
    # Structured data
    # ------------------------------------------------------------

    def _arh_organization_jsonld(self, base):
        # shortcut: name, address, phones and hours repeat the footer text. If
        # one of them changes in the footer, change it here too.
        return {
            '@type': ['EducationalOrganization', 'LocalBusiness'],
            '@id': base + '/#organization',
            'name': 'آکادمی آراهوش',
            'alternateName': ['آموزشگاه فنی حرفه‌ای آزاد آراهوش', 'Arahoosh Academy'],
            'url': base + '/',
            'logo': '%s/web/image/website/%s/logo' % (base, self.id),
            'image': base + '/website_arahoosh/static/src/img/og.png',
            'telephone': ['+989913059242', '+983133763377'],
            'address': {
                '@type': 'PostalAddress',
                'streetAddress': 'اصفهان، درچه، خیابان آیت‌الله درچه‌ای، قبل از کوچه ۶، آموزشگاه آراهوش',
                'addressLocality': 'درچه',
                'addressRegion': 'اصفهان',
                'addressCountry': 'IR',
            },
            'geo': {'@type': 'GeoCoordinates', 'latitude': 32.620493, 'longitude': 51.55571},
            'openingHoursSpecification': [{
                '@type': 'OpeningHoursSpecification',
                'dayOfWeek': ['Saturday', 'Sunday', 'Monday', 'Tuesday', 'Wednesday'],
                'opens': opens,
                'closes': closes,
            } for opens, closes in (('09:00', '12:00'), ('16:00', '18:00'))],
            'sameAs': [
                'https://instagram.com/arahoosh',
                'https://t.me/arahoosh',
                'https://eitaa.com/arahoosh',
            ],
        }

    def _arh_course_list_jsonld(self):
        """schema.org ItemList of the published courses."""
        self.ensure_one()
        base = self.get_base_url()
        org = {'@id': base + '/#organization'}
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
                    'courseMode': ['onsite', 'online'] if 'آنلاین' in (course.arh_course_mode or '') else ['onsite'],
                    'location': org,
                },
            }
            if course.arh_course_level:
                entry['educationalLevel'] = course.arh_course_level
            if course._arh_syllabus_lines():
                entry['teaches'] = course._arh_syllabus_lines()
            if course.list_price:
                entry['offers'] = {
                    '@type': 'Offer',
                    'price': course.list_price,
                    'priceCurrency': self.company_id.currency_id.name,
                    'url': base + course.website_url,
                    'category': 'Paid',
                }
            items.append({'@type': 'ListItem', 'position': position, 'item': entry})
        return {
            '@type': 'ItemList',
            '@id': base + '/courses#courses',
            'name': 'دوره‌های آموزشی آراهوش',
            'itemListElement': items,
        }

    def _arh_courses_jsonld(self):
        """Kept for website copies of the 1.x views that still call it."""
        data = {'@context': 'https://schema.org', **self._arh_course_list_jsonld()}
        return scriptsafe.dumps(data, ensure_ascii=False)

    def _arh_faq_jsonld(self):
        """Questions read from the live /faq view, so that the structured data
        follows what is edited in the website builder."""
        self.ensure_one()
        view = self.env['ir.ui.view'].sudo().with_context(website_id=self.id)._get_template_view(
            'website_arahoosh.faq', raise_if_not_found=False)
        if not view:
            return []
        try:
            arch = view._get_combined_arch()
        except (ValueError, UserError, etree.LxmlError):
            _logger.warning("Arahoosh: FAQ structured data skipped, the view cannot be read", exc_info=True)
            return []
        questions = []
        for details in arch.iter('details'):
            summary = details.find('summary')
            if summary is None:
                continue
            question = _arh_text(summary)
            parts = [details.text or '']
            for child in details:
                if child is not summary:
                    parts.append(''.join(child.itertext()))
                parts.append(child.tail or '')
            answer = ' '.join(' '.join(parts).split())
            if question and answer:
                questions.append({
                    '@type': 'Question',
                    'name': question,
                    'acceptedAnswer': {'@type': 'Answer', 'text': answer},
                })
        return questions

    def _arh_jsonld(self, page):
        """JSON-LD of an Arahoosh page, passed to website.layout as
        ``structured_data`` (it replaces Odoo's default block)."""
        self.ensure_one()
        base = self.get_base_url()
        graph = [self._arh_organization_jsonld(base)]
        if page == 'home':
            graph.append({
                '@type': 'WebSite',
                '@id': base + '/#website',
                'url': base + '/',
                'name': 'آکادمی آراهوش',
                'inLanguage': 'fa',
                'publisher': {'@id': base + '/#organization'},
            })
        if page in _ARH_CRUMBS:
            name, url = _ARH_CRUMBS[page]
            graph.append({
                '@type': 'BreadcrumbList',
                '@id': base + url + '#breadcrumb',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': position, 'name': label, 'item': base + path}
                    for position, (label, path) in enumerate([('خانه', '/'), (name, url)], start=1)
                ],
            })
        if page == 'courses':
            graph.append(self._arh_course_list_jsonld())
        if page == 'faq':
            questions = self._arh_faq_jsonld()
            if questions:
                graph.append({'@type': 'FAQPage', '@id': base + '/faq#faq', 'mainEntity': questions})
        return scriptsafe.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)

    # ------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------

    def _arh_setup_footer(self):
        """Show the shared Arahoosh footer, which extends website.footer_custom.

        Writes only what differs, so running it again changes nothing.
        """
        for website in self:
            # website_id in context: a write makes a website copy of the view.
            View = self.env['ir.ui.view'].with_context(website_id=website.id, active_test=False)
            views = View.search([
                '|', ('key', 'in', ['website.footer_custom', 'website.footer_no_copyright']),
                ('key', '=like', 'website.template_footer_%'),
                ('website_id', 'in', (False, website.id)),
            ]).filter_duplicate()
            for view in views:
                if view.key == 'website.footer_no_copyright':
                    # That bar also holds the language selector.
                    if len(website.language_ids) > 1:
                        continue
                    wanted = True
                else:
                    wanted = view.key == 'website.footer_custom'
                if view.active != wanted:
                    view.active = wanted
