import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError

_ARH_SLUG_RE = re.compile(r'[^a-z0-9-]+')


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

    def _arh_syllabus_lines(self):
        self.ensure_one()
        return [line.strip() for line in (self.arh_course_syllabus or '').splitlines() if line.strip()]
