# Arahoosh Academy Website (`website_arahoosh`)

Odoo 20 addon. Adds the Arahoosh pages as real Odoo website pages (editable in
the website builder, with SEO metadata and structured data) and a contact form
that creates CRM leads.

## What it installs

| URL | What |
| --- | --- |
| `/` | Homepage (replaces the content of the stock homepage) |
| `/courses` | Every published course product, with syllabus, price, "buy online" and Course structured data |
| `/about` | Mission, story, values, teachers |
| `/location` | Address, map links (Neshan, Balad, Google), how to get there |
| `/faq` | FAQ with FAQPage structured data |
| `/contact` | Chat-style lead form + contact channels; `/contactus` redirects here (301) |

| `/shop` | Odoo eCommerce, restyled with the Arahoosh colors, hero and footer |

## Courses = products (no static HTML)

The module depends on **Sales** (`sale_management`) and **eCommerce**
(`website_sale`). A course is any sellable, published product in the
eCommerce category **دوره‌های آموزشی**. The 8 original courses are created as
products on install (price 0 = "call for tuition"; set the real price).

To add a course: Sales > Products > New, type Service, set the price, tab
*Sales/eCommerce*: category "دوره‌های آموزشی", publish. Tab **Course (website)**:
anchor (e.g. `unity`), badge, color, age, duration, level, syllabus (one
topic per line). It then shows on `/shop`, `/courses`, the homepage grid and
as a choice in the contact form (leads get a "دوره: <name>" tag).

Every course card and block links to its shop page; the shop page shows the
course facts and syllabus under the add-to-cart block.

## Online payment

Website > Configuration > Payment Providers: activate a provider and set the
company currency (Rial/Toman). Odoo core ships no Iranian gateway: install a
provider module for Zarinpal, IDPay, Pay.ir, Sep, etc. (Odoo Apps store or
your PSP), then enable it there. "Wire Transfer" works as a manual fallback.

## Header and colors

The header gets two branded buttons ("ثبت‌نام آنلاین" to /shop and
"مشاوره رایگان" to /contact) and Arahoosh styling; Odoo buttons
(`btn-primary` blue, `btn-secondary` yellow) use the keyboard-key look on all
pages. Styles live in `static/src/site/site.scss`.

Leads land in **CRM** with tags (audience, courses, in person/online), source
"Arahoosh website form", phone normalised to `09xxxxxxxxx` (Persian digits OK).

## Install

1. Copy `website_arahoosh/` into your custom addons path.
2. Restart Odoo, Apps > Update Apps List, install "Arahoosh Academy Website".
3. Settings > Languages: activate Persian (fa_IR), set it as the website's
   default language (Website > Settings).
4. Website > Edit: set the header logo (`static/src/img/arahoosh_icon.svg`)
   and Theme colors: red `#E8352B`, blue `#2D6CC0`, yellow `#FFC81F`,
   ink `#141B2B`.

## Before going live: replace placeholders

Search the `views/` folder for these and put real values in (or edit them
afterwards in the website builder):

- done: phone/WhatsApp 0991-305-9242, address (درچه، خیابان آیت‌الله درچه، قبل از کوچه ۶),
  coordinates 32.620493,51.555710, Neshan link, hours (Sat-Wed 9-12 and 16-18)
- the two "مغازه" boxes on the small map: put the real shop names in the SVG
- social handles `@arahoosh` (Telegram, Instagram, Eitaa, Bale)
- domain `https://arahoosh.ir` inside the `application/ld+json` blocks
- stats (+2000, 92%), testimonials, teacher names, license number (۰۰۰۰): real data only
- course prices (seeded at 0)

## Notes

- If you had already edited the homepage in the builder, Odoo keeps your
  edited copy. Website > Site > Pages > Home, or "Reset" the view, to see
  the new one.
- Our pages and the shop/product pages hide Odoo's footer and show the
  Arahoosh one. Blog, cart and checkout keep Odoo's footer.
- The stylesheet is written right-to-left and is excluded from Odoo's
  automatic RTL mirroring on purpose.
- Tests: `odoo-bin -d <db> -i website_arahoosh --test-tags /website_arahoosh`
