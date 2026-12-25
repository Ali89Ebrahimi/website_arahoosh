import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return
    # Keep the views as they are now, including what was edited in the website
    # builder. The table is never overwritten: a second run keeps the first copy.
    cr.execute(r"""
        CREATE TABLE IF NOT EXISTS arh_backup_view_2_0 AS
        SELECT * FROM ir_ui_view
         WHERE key LIKE 'website\_arahoosh.%'
            OR key LIKE 'website.template\_footer\_%'
            OR key IN ('website.footer_custom', 'website.footer_no_copyright')
            OR inherit_id IN (SELECT id FROM ir_ui_view WHERE key LIKE 'website\_arahoosh.%')
    """)
    _logger.info("Arahoosh: views backed up in table arh_backup_view_2_0")
    # The new views must load; the pages keep their SEO texts.
    cr.execute("""
        UPDATE ir_model_data SET noupdate = (model = 'website.page')
         WHERE module = 'website_arahoosh' AND model IN ('ir.ui.view', 'website.page')
    """)
