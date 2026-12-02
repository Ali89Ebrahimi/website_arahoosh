import logging

from odoo.http import Controller, request, route

_logger = logging.getLogger(__name__)


class ArahooshContact(Controller):

    @route('/contact', type='http', auth='public', website=True, sitemap=False)
    def contact(self, **kwargs):
        # Rendered by a route (not a cached website.page) so the CSRF token of
        # the no-JS fallback form always belongs to the visitor's session. The
        # page record only carries the SEO metadata and the sitemap entry.
        page = request.env.ref('website_arahoosh.contact_page', raise_if_not_found=False)
        return request.render('website_arahoosh.contact', {'main_object': page})

    @route('/arahoosh/lead', type='jsonrpc', auth='public', website=True, methods=['POST'])
    def lead_json(self, **post):
        data = self._arh_prepare_lead_data(post, post.get('courses') or [])
        return self._arh_create_lead(data)

    @route('/arahoosh/lead/submit', type='http', auth='public', website=True, methods=['POST'])
    def lead_form(self, **post):
        # Fallback for visitors without JavaScript; CSRF stays enabled.
        courses = request.httprequest.form.getlist('course')
        result = self._arh_create_lead(self._arh_prepare_lead_data(post, courses))
        if result['ok']:
            return request.render('website_arahoosh.contact_thanks')
        return request.redirect('/contact?error=%s' % result['error'])

    def _arh_prepare_lead_data(self, post, courses):
        # Whitelist: only these keys ever reach the model.
        keys = ('name', 'phone', 'who', 'mode', 'time', 'message', 'website_hp')
        data = {key: post.get(key) for key in keys if isinstance(post.get(key), str)}
        data['courses'] = [c for c in courses if isinstance(c, str)] if isinstance(courses, list) else []
        return data

    def _arh_create_lead(self, data):
        # sudo: public visitors cannot create crm.lead records. The model
        # method validates every value and maps choices to known records
        # server-side, so no visitor input selects a model, record or field.
        try:
            return request.env['crm.lead'].sudo()._arh_create_from_website(data)
        except Exception:
            _logger.exception("Arahoosh lead creation failed")
            return {'ok': False, 'error': 'server'}
