# website_arahoosh 2.0.0 → 2.5.1

## Changes

**Fixes**
- Home page: Odoo 20 `blog.post` field `post_date` replaced by `published_date`.
- Course card artwork shows again (Odoo 20 `t-call` parameters).

**Design**
- New header: submenus, mobile menu, cart, sign in / sign up.
- Course cards: flip on hover, second click opens the course, shorter content.
- New layout for `/shop` (search and filters) and course pages.
- Blog list and article pages restyled; table of contents follows reading; covers no longer cropped.
- Account pages (`/my`) restyled; white call-to-action section; smooth wheel scrolling.
- Blog commenting is hidden.

**Features**
- Enamad code in the footer, editable.
- Contact form creates a lead and also sends an email, an Odoo notification and a to-do.
- Editable course FAQ, extra course content, header, shop and section texts.

**Technical**
- New dependency: `website_blog`.
- New model `arh.course.faq`; new fields on `website` and `product.template`.
- Migrations 2.1.0 to 2.5.0 run during the upgrade.

## Before the upgrade
1. Rehearse on a copy of the production database.
2. Back up database and filestore:

       docker exec odoo_db_ara sh -c 'pg_dump -U "$POSTGRES_USER" -Fc arahoosh' > arahoosh.dump
       docker cp odoo_app_ara:/var/lib/odoo/filestore/arahoosh ./filestore-arahoosh

3. Website-builder edits to the shop and course pages will be replaced. Home page course cards are replaced too.
4. If production uses `website_blog_clean_url`, deploy and upgrade it as well (it needs `blog_post.slug`).

## Upgrade (expect downtime)
Deploy the code, then upgrade immediately. Pages fail until the new columns exist.

    docker exec -it odoo_app_ara /entrypoint.sh odoo -d arahoosh -u website_arahoosh --stop-after-init --no-http
    docker restart odoo_app_ara

Check the output for `ERROR` or `Traceback` before reopening the site.

## After the upgrade
- Website → Configuration → Websites → **Arahoosh** tab: notification email and user, phone, Enamad.
- Configure an outgoing mail server and send a test contact request.
- Enable "Free sign up" if visitors should register.
- Check signed out, on desktop and phone: home, `/shop`, a course, cart and checkout, a blog post, `/contact`, sign up, `/my`.
- Check that the Enamad logo loads on the real domain.

## Rollback
Restore the database dump, the filestore **and** the old module folder together. Restoring only the code is not enough.

## 2.5.2
- An uploaded product image now replaces the drawn artwork on cards and course pages.
