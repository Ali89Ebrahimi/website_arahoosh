import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError

_ARH_SLUG_RE = re.compile(r'[^a-z0-9-]+')
_ARH_AUDIENCES = ('kid', 'teen', 'adult')
_ARH_CATEGORIES = {
    'icdl': 'office', 'excel': 'office', 'python': 'code', 'android': 'code',
    'python-advanced': 'code', 'android-intermediate': 'code', 'graphic': 'design',
    'web': 'design', 'network': 'tech', 'kids': 'kids', 'ai': 'ai', 'ai-content': 'ai',
}
# Guess the artwork from the course name when the anchor is empty. Order matters.
_ARH_KEYWORDS = (
    ('icdl', ('icdl',)), ('kids', ('اسکرچ', 'کودک')),
    ('ai-content', ('تولید محتوا',)), ('ai', ('هوش مصنوعی',)),
    ('python-advanced', ('پایتون پیشرفته',)), ('python', ('پایتون',)),
    ('android-intermediate', ('اندروید متوسطه', 'اندروید پیشرفته')), ('android', ('اندروید',)),
    ('excel', ('اکسل',)), ('graphic', ('فتوشاپ', 'گرافیک')),
    ('network', ('شبکه',)), ('web', ('طراحی سایت', 'طراحی وب')),
)
_ARH_TONES = {'y': 'yellow', 'b': 'blue', 'r': 'red', 'k': 'ink'}
# Audience of the courses the module knows, used to fill an empty choice.
_ARH_DEFAULT_AUDIENCES = {
    'icdl': _ARH_AUDIENCES,
    'kids': ('kid',),
    **dict.fromkeys((
        'python', 'web', 'graphic', 'excel', 'network', 'ai', 'android',
        'android-intermediate', 'python-advanced', 'ai-content',
    ), ('teen', 'adult')),
}


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    arh_is_course = fields.Boolean(
        string="Arahoosh course",
        compute='_compute_arh_is_course',
        help="True when the product sits in the 'Courses' eCommerce category "
             "(or one of its children). Those products are listed on /courses, "
             "on the homepage and in the contact form.",
    )
    arh_course_slug = fields.Char(
        string="Course anchor",
        help="Short latin id used in links such as /courses#python and "
             "/contact?course=python. Lowercase letters, digits and dashes.",
    )
    arh_course_badge = fields.Char(string="Badge text", size=6, help="Short label on the colored square, e.g. py, ICDL, </>.")
    arh_course_color = fields.Selection(
        [('y', "Yellow"), ('b', "Blue"), ('r', "Red"), ('k', "Ink")],
        string="Badge color", default='b',
    )
    arh_course_is_new = fields.Boolean(string="Show 'new' tag")
    arh_for_kid = fields.Boolean(string="For children")
    arh_for_teen = fields.Boolean(string="For teenagers")
    arh_for_adult = fields.Boolean(string="For adults")
    arh_course_subtitle = fields.Char(string="SEO subtitle", translate=True)
    arh_course_intro = fields.Text(string="Course introduction", translate=True)
    arh_course_age = fields.Char(string="Age", translate=True)
    arh_course_duration = fields.Char(string="Duration", translate=True)
    arh_course_level = fields.Char(string="Level", translate=True)
    arh_course_mode = fields.Char(string="Class type", translate=True)
    arh_course_syllabus = fields.Text(string="Syllabus", translate=True, help="One topic per line.")

    @api.depends('public_categ_ids')
    def _compute_arh_is_course(self):
        categ = self.env.ref('website_arahoosh.public_category_courses', raise_if_not_found=False)
        for product in self:
            product.arh_is_course = bool(categ) and bool(
                product.public_categ_ids.filtered_domain([('id', 'child_of', categ.id)])
            )

    @api.constrains('arh_course_slug')
    def _check_arh_course_slug(self):
        for product in self.filtered('arh_course_slug'):
            if product.arh_course_slug != self._arh_clean_slug(product.arh_course_slug):
                raise ValidationError(self.env._(
                    "Course anchor may only contain lowercase latin letters, digits and dashes."))
            if self.search_count([('arh_course_slug', '=', product.arh_course_slug), ('id', '!=', product.id)]):
                raise ValidationError(self.env._(
                    "Another product already uses the course anchor %s.", product.arh_course_slug))

    @api.onchange('arh_course_slug')
    def _onchange_arh_course_slug(self):
        if self.arh_course_slug:
            self.arh_course_slug = self._arh_clean_slug(self.arh_course_slug)

    @api.model
    def _arh_clean_slug(self, value):
        return _ARH_SLUG_RE.sub('-', (value or '').strip().lower()).strip('-')[:40]

    def _arh_anchor(self):
        self.ensure_one()
        return self.arh_course_slug or 'course-%d' % self.id

    def _arh_art_key(self):
        self.ensure_one()
        if self.arh_course_slug in _ARH_CATEGORIES:
            return self.arh_course_slug
        name = (self.name or '').lower()
        return next((key for key, words in _ARH_KEYWORDS if any(w in name for w in words)), '')

    def _arh_category(self):
        self.ensure_one()
        return _ARH_CATEGORIES.get(self._arh_art_key(), '')

    def _arh_card_topics(self):
        """Short topic names for the back of a card: no bullet, no description."""
        self.ensure_one()
        topics = (re.split('[:：؛]', line.lstrip(' •▪◾●-*'))[0].strip()
                  for line in self._arh_syllabus_lines())
        return [topic for topic in topics if topic][:4]

    def _arh_search_text(self):
        self.ensure_one()
        return ' '.join(filter(None, [
            self.name, self._arh_art_key(), self.description_sale,
            self.arh_course_subtitle, self.arh_course_syllabus]))

    def _arh_syllabus_lines(self):
        self.ensure_one()
        return [line.strip() for line in (self.arh_course_syllabus or '').splitlines() if line.strip()]

    def _arh_groups(self):
        """Audience filters of /courses that show this course. With nothing
        ticked it shows under all of them."""
        self.ensure_one()
        groups = [who for who in _ARH_AUDIENCES if self['arh_for_%s' % who]]
        return ' '.join(groups or _ARH_AUDIENCES)

    def _arh_tone(self):
        self.ensure_one()
        return _ARH_TONES.get(self.arh_course_color, 'blue')

    def _arh_badge(self):
        self.ensure_one()
        return self.arh_course_badge or (self.name or '')[:2]

    @api.model
    def _arh_set_default_audiences(self):
        """Tick the audience of known courses that have none yet."""
        courses = self.with_context(active_test=False).search(
            [('arh_course_slug', 'in', list(_ARH_DEFAULT_AUDIENCES))])
        for course in courses:
            if not any(course['arh_for_%s' % who] for who in _ARH_AUDIENCES):
                course.write({'arh_for_%s' % who: True for who in _ARH_DEFAULT_AUDIENCES[course.arh_course_slug]})
