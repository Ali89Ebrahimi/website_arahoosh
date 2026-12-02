import re

from markupsafe import Markup

from odoo import Command, api, models

_ARH_WHO = ('parent', 'teen', 'adult')
_ARH_MODES = ('onsite', 'online', 'any')
_ARH_TIMES = ('morning', 'noon', 'evening', 'any')
# Persian and Arabic-Indic digits, mapped to ASCII.
_ARH_DIGITS = str.maketrans('\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9'
                            '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669',
                            '01234567890123456789')
_ARH_MOBILE_RE = re.compile(r'^09\d{9}$')


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    @api.model
    def _arh_normalize_phone(self, phone):
        digits = re.sub(r'\D', '', (phone or '').translate(_ARH_DIGITS))
        if digits.startswith('98') and len(digits) == 12:
            digits = '0' + digits[2:]
        return digits

    @api.model
    def _arh_course_tag(self, course):
        """CRM tag of a course product: the shipped tag for the 8 original
        courses, otherwise a "دوره: <name>" tag, created on first use."""
        tag = self.env.ref(f'website_arahoosh.crm_tag_course_{course.arh_course_slug}', raise_if_not_found=False) \
            if course.arh_course_slug else False
        if tag:
            return tag
        name = 'دوره: %s' % course.name
        Tag = self.env['crm.tag']
        return Tag.search([('name', '=', name)], limit=1) or Tag.create({'name': name, 'color': 3})

    @api.model
    def _arh_create_from_website(self, data):
        """Create a lead from the Arahoosh contact form.

        :param dict data: raw visitor input (already whitelisted by the controller)
        :return: ``{'ok': True}`` or ``{'ok': False, 'error': <code>}``
        """
        if data.get('website_hp'):
            # Honeypot filled in: a bot. Pretend success, store nothing.
            return {'ok': True}
        name = (data.get('name') or '').strip()[:100]
        if not name:
            return {'ok': False, 'error': 'name'}
        phone = self._arh_normalize_phone(data.get('phone'))
        if not _ARH_MOBILE_RE.match(phone):
            return {'ok': False, 'error': 'phone'}

        who = data.get('who') if data.get('who') in _ARH_WHO else False
        mode = data.get('mode') if data.get('mode') in _ARH_MODES else False
        time = data.get('time') if data.get('time') in _ARH_TIMES else False
        # Courses are the published course products of the website: a visitor
        # can only pick one of those, never an arbitrary record.
        # No dependency on the current website/request: look the courses up
        # directly by their anchor, restricted to published, sellable products.
        slugs = [c for c in dict.fromkeys(data.get('courses') or []) if isinstance(c, str)]
        courses = self.env['product.template'].search([
            ('arh_course_slug', 'in', slugs),
            ('is_published', '=', True),
            ('sale_ok', '=', True),
        ], order='website_sequence, id') if slugs else self.env['product.template']
        message = (data.get('message') or '').strip()[:2000]

        tags = self.env['crm.tag']
        for course in courses:
            tags |= self._arh_course_tag(course)
        tag_xmlids = []
        if who:
            tag_xmlids.append(f'website_arahoosh.crm_tag_who_{who}')
        if mode in ('onsite', 'online'):
            tag_xmlids.append(f'website_arahoosh.crm_tag_mode_{mode}')
        for xmlid in tag_xmlids:
            tags |= self.env.ref(xmlid, raise_if_not_found=False) or self.env['crm.tag']

        who_labels = {
            'parent': self.env._("Parent, for their child"),
            'teen': self.env._("Teenager"),
            'adult': self.env._("Adult"),
        }
        mode_labels = {
            'onsite': self.env._("In person"),
            'online': self.env._("Online"),
            'any': self.env._("No preference"),
        }
        time_labels = {
            'morning': self.env._("Morning"),
            'noon': self.env._("Noon"),
            'evening': self.env._("Evening"),
            'any': self.env._("Any time"),
        }
        lines = [
            self.env._("Audience: %s", who_labels.get(who, '-')),
            self.env._("Class type: %s", mode_labels.get(mode, '-')),
            self.env._("Best time to call: %s", time_labels.get(time, '-')),
            self.env._("Courses: %s", '، '.join(courses.mapped('name')) if courses else '-'),
        ]
        if message:
            lines.append(self.env._("Message: %s", message))

        source = self.env.ref('website_arahoosh.utm_source_website_arahoosh', raise_if_not_found=False)
        self.create([{
            'name': self.env._("Website: %(name)s", name=name),
            'contact_name': name,
            'phone': phone,
            'description': Markup('<br/>').join(lines),
            'tag_ids': [Command.set(tags.ids)],
            'source_id': source.id if source else False,
        }])
        return {'ok': True}
