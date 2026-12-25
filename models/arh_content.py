from odoo import fields, models


class ArhCourseFaq(models.Model):
    _name = 'arh.course.faq'
    _description = 'Course FAQ'
    _order = 'sequence, id'

    sequence = fields.Integer(default=10)
    product_tmpl_id = fields.Many2one(
        'product.template', string="Course", ondelete='cascade', index=True,
        help="Empty: shown on every course that has no FAQ of its own.")
    question = fields.Char(required=True)
    answer = fields.Text(required=True)


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    arh_faq_ids = fields.One2many('arh.course.faq', 'product_tmpl_id', string="FAQ")
    arh_extra_html = fields.Html(string="Extra page content", sanitize_attributes=False)

    def _arh_faqs(self):
        self.ensure_one()
        return self.arh_faq_ids or self.env['arh.course.faq'].search([('product_tmpl_id', '=', False)])
