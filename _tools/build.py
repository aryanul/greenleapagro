# Static site generator for greenleapagro.com. Run: python3 -I _tools/build.py
import json, os, re
from html import escape as E
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'site'
IMG = OUT / 'assets/img'
PRODUCTS = json.load(open(ROOT / '_tools/products.json', encoding='utf-8'))
BY = {p['slug']: p for p in PRODUCTS}

PHONE, PHONE_T, WA = '+91 98303 91947', '+919830391947', '919830391947'
ADDRESS = '13, Ustad Amir Khan Sarani, P-725, New Alipore, Kolkata 700053, West Bengal'
GST = '19AAXFG5576C1ZT'
SITE = 'https://greenleapagro.com'

# category -> (filter key, label)
CAT = {
    'Structures': ('structures', 'Structures'), 'Shading & Netting': ('netting', 'Netting'),
    'Propagation': ('propagation', 'Propagation'), 'Growing Media': ('media', 'Growing Media'),
    'Field Systems': ('field', 'Field & Ground'), 'Ground Layer': ('field', 'Field & Ground'),
    'Urban & Organic': ('urban', 'Urban & Organic'),
}
FILTERS = [('all', 'All products'), ('structures', 'Polyhouse & Structures'), ('netting', 'Shade & Netting'),
           ('propagation', 'Propagation'), ('media', 'Growing Media'), ('field', 'Irrigation & Ground'), ('urban', 'Urban & Organic')]
ORDER = ['polyhouse-systems', 'greenhouse-systems', 'agro-shade-nets', 'seedling-trays', 'insect-nets', 'cocopeat-blocks',
         'irrigation-systems', 'mulching-films', 'greenhouse-accessories', 'anti-hail-nets', 'root-trainers', 'grow-bags',
         'cocopeat-discs', 'ground-cover-weed-mat', 'sericulture-nets', 'rose-bud-nets', 'other-nets', 'vertical-gardening', 'organic-farming']
MEGA = [
    ('Structures & Field', ['polyhouse-systems', 'greenhouse-systems', 'greenhouse-accessories', 'irrigation-systems', 'mulching-films', 'ground-cover-weed-mat']),
    ('Shading & Netting', ['agro-shade-nets', 'insect-nets', 'anti-hail-nets', 'sericulture-nets', 'rose-bud-nets', 'other-nets']),
    ('Propagation & Media', ['seedling-trays', 'root-trainers', 'cocopeat-blocks', 'cocopeat-discs', 'grow-bags']),
    ('Urban & Organic', ['vertical-gardening', 'organic-farming']),
]
# product hero images that the old site never had: Flow-generated stand-ins first, then old category shots
FALLBACK = {'cocopeat-discs': 'cat-cocopeat-discs', 'greenhouse-systems': 'cat-greenhouse', 'ground-cover-weed-mat': 'cat-ground-cover',
            'grow-bags': 'cat-grow-bags', 'insect-nets': 'cat-insect-nets', 'greenhouse-accessories': 'cat-accessories',
            'cocopeat-blocks': 'blog-cocopeat-ec', 'irrigation-systems': 'blog-drip', 'mulching-films': 'blog-micron', 'organic-farming': 'vertical-gardening-g3'}

PRODUCT_VIDEO = {'polyhouse-systems': 'polyhouse-aerial', 'agro-shade-nets': 'shadenet-aerial', 'greenhouse-systems': 'sunrise', 'seedling-trays': 'seedlings'}


def img(slug):
    for name in (f'gen/{slug}', f'p/{slug}-hero', f'p/{FALLBACK.get(slug, "")}'):
        if (IMG / f'{name}.webp').exists():
            return f'assets/img/{name}.webp'
    return 'assets/img/projects/site-03.webp'


def gallery(p):
    out = [(f'assets/img/p/{Path(f).stem}.webp', cap) for f, cap in p.get('gallery', []) if (IMG / f'p/{Path(f).stem}.webp').exists()]
    return out


def short(p):
    s = re.split(r'(?<=\.)\s', p['lede'])[0]
    return s


ICON = {
    'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    'chev': '<svg viewBox="0 0 12 8" fill="none" aria-hidden="true"><path d="M1 1.5 6 6.5l5-5" stroke="currentColor" stroke-width="1.6"/></svg>',
    'wa': '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.2-.5-2.4-1.5-.9-.8-1.5-1.8-1.6-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.7 15.6 2.2 13.8 2.2 12 2.2 6.6 6.6 2.2 12 2.2c2.6 0 5.1 1 6.9 2.9 1.8 1.9 2.9 4.3 2.9 6.9 0 5.4-4.4 9.8-9.8 9.8zm8.4-18.2C18.1 1.3 15.1 0 12 0 5.4 0 0 5.4 0 12c0 2.1.6 4.2 1.6 6L0 24l6.2-1.6c1.8 1 3.8 1.5 5.8 1.5 6.6 0 12-5.4 12-12 0-3.2-1.2-6.2-3.6-8.4z"/></svg>',
    'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    'clock': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    'doc': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/></svg>',
    'cal': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
    'trace': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 7h16M4 12h10M4 17h6"/><circle cx="18" cy="16" r="3"/><path d="m20.2 18.2 1.8 1.8"/></svg>',
    'map': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/></svg>',
}
LOGO = '''<svg viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="19" stroke="#c9a55f" stroke-width="1.2" opacity=".6"/><path d="M20 31c0-7 4-12 10-14-1 8-4 12-10 14Z" fill="#6fae5f"/><path d="M20 31c0-8-4-13-10-15 1 9 4 13 10 15Z" fill="#c9a55f"/><path d="M20 32V17" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/></svg>'''


def logo(r):
    return f'<a class="logo" href="{r}index.html" aria-label="GreenLeap Enterprises, home">{LOGO}<span><span class="logo__word">Green<em>Leap</em></span><span class="logo__tag">Agri Infrastructure</span></span></a>'


def header(r, cur, solid):
    mega = ''.join(f'<div><h4>{E(t)}</h4><ul>' + ''.join(f'<li><a href="{r}products/{s}.html">{E(BY[s]["name"])}</a></li>' for s in ss) + '</ul></div>' for t, ss in MEGA)
    links = [('index.html', 'Home'), ('about.html', 'About'), (None, 'Products'), ('quality.html', 'Quality'), ('gallery.html', 'Gallery'), ('blog.html', 'Blog'), ('contact.html', 'Contact')]
    nav = ''
    for href, label in links:
        if href is None:
            nav += f'<div class="nav__drop"><button type="button" aria-expanded="false" aria-haspopup="true">Products {ICON["chev"]}</button><div class="mega">{mega}<div style="grid-column:1/-1"><a class="link" href="{r}products.html">View all 19 products {ICON["arrow"]}</a></div></div></div>'
        else:
            nav += f'<a href="{r}{href}"{" aria-current=page" if cur == href else ""}>{label}</a>'
    dmega = ''.join(f'<li><a href="{r}products/{s}.html">{E(BY[s]["name"])}</a></li>' for s in ORDER)
    dnav = ''.join(f'<a href="{r}{h}">{l}</a>' if h else f'<details><summary>Products</summary><ul><li><a href="{r}products.html">All products</a></li>{dmega}</ul></details>' for h, l in links)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="hdr{' hdr--solid' if solid else ''}"><div class="wrap hdr__in">{logo(r)}<nav class="nav" aria-label="Primary">{nav}</nav><a class="btn btn--primary hdr__cta" href="{r}contact.html">Get a quote</a><button class="burger" type="button" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button></div></header>
<div class="drawer" role="dialog" aria-modal="true" aria-label="Menu"><button class="drawer__close" type="button" aria-label="Close menu">&times;</button><nav>{dnav}</nav><a class="btn btn--primary" href="{r}contact.html">Get a quote</a><a class="btn btn--wa" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp us</a></div>'''


def footer(r):
    cols = ''.join(f'<li><a href="{r}products/{s}.html">{E(BY[s]["name"])}</a></li>' for s in ORDER[:8])
    return f'''<footer class="ftr"><div class="wrap"><div class="ftr__top">
<div>{logo(r)}<p>Polyhouses, shade-net houses, propagation and growing media for growers across Eastern India. Specified against the crop, in writing.</p><a class="btn btn--primary" href="{r}contact.html">Request a specification {ICON["arrow"]}</a></div>
<div><h4>Products</h4><ul>{cols}<li><a href="{r}products.html">All products</a></li></ul></div>
<div><h4>Company</h4><ul><li><a href="{r}about.html">About us</a></li><li><a href="{r}quality.html">Quality</a></li><li><a href="{r}gallery.html">Gallery</a></li><li><a href="{r}blog.html">Notes &amp; guidance</a></li><li><a href="{r}contact.html">Contact</a></li></ul></div>
<div><h4>Visit &amp; call</h4><ul><li>{E(ADDRESS)}</li><li><a href="tel:{PHONE_T}">{PHONE}</a></li><li><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a></li><li>Mon–Fri 10:00–19:00 · Sat 10:00–16:00</li><li>GST {GST}</li></ul></div>
</div><p class="ftr__big" aria-hidden="true">GreenLeap</p><div class="ftr__bot"><span>© <span id="year">2026</span> GreenLeap Enterprises, Kolkata</span><nav><a href="{r}privacy.html">Privacy</a><a href="{r}terms.html">Terms</a><a href="{r}sitemap.xml">Sitemap</a></nav></div></div></footer>
<a class="wa-float" href="https://wa.me/{WA}" target="_blank" rel="noopener" aria-label="Chat on WhatsApp">{ICON["wa"]}</a>'''


def page(path, title, desc, body, cur=None, solid=False, image='assets/video/hero-drone.jpg'):
    depth = path.count('/')
    r = '../' * depth
    html = f'''<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{SITE}/{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:image" content="{SITE}/{image}"><meta name="theme-color" content="#14301f">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/css/style.css">
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "LocalBusiness", "name": "GreenLeap Enterprises", "url": SITE, "telephone": PHONE_T, "foundingDate": "2016", "address": {"@type": "PostalAddress", "streetAddress": "13, Ustad Amir Khan Sarani, P-725, New Alipore", "addressLocality": "Kolkata", "postalCode": "700053", "addressRegion": "West Bengal", "addressCountry": "IN"}})}</script>
</head><body>
{header(r, cur, solid)}
<main id="main">{body.replace('{r}', r)}</main>
{footer(r)}
<script src="{r}assets/js/main.js" defer></script>
</body></html>'''
    dest = OUT / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(html, encoding='utf-8')


def pcard(p, feature=False):
    key, label = CAT[p['category']]
    return f'''<a class="pcard{' pcard--feature' if feature else ''} rv" href="{{r}}products/{p['slug']}.html" data-cat="{key}"><div class="pcard__img"><img src="{{r}}{img(p['slug'])}" alt="{E(p['name'])}" loading="lazy" width="600" height="450"></div><div class="pcard__body"><span class="pcard__tag">{E(label)}</span><h3>{E(p['name'])}</h3><p>{E(short(p) if not feature else p['lede'])}</p><span class="pcard__go">View product {ICON["arrow"]}</span></div></a>'''


def product_grid():
    pills = ''.join(f'<button type="button" data-f="{k}" aria-pressed="{str(k == "all").lower()}">{l}</button>' for k, l in FILTERS)
    cards = ''.join(pcard(BY[s], feature=(i == 0)) for i, s in enumerate(ORDER))
    ask = f'<a class="pcard pcard--ask rv" href="{{r}}contact.html" data-cat="all"><span class="pcard__tag" style="color:var(--cream)">Not sure what you need?</span><h3>Tell us the crop. We’ll specify the system.</h3><p>Send the crop, plot size and district. You get a written recommendation, not a price list.</p><span class="pcard__go">Talk to us {ICON["arrow"]}</span></a>'
    return f'<div class="filters" data-filter-group=".pgrid .pcard" role="group" aria-label="Filter products">{pills}</div><div class="pgrid">{cards}{ask}</div>'


def enquiry_form(page_name, options=None, heading='Tell us about the crop'):
    opts = options or (['Not sure, please advise'] + [BY[s]['name'] for s in ORDER] + ['Multiple / full project'])
    o = ''.join(f'<option>{E(x)}</option>' for x in opts)
    return f'''<form class="form js-enquiry" action="{{r}}contact.php" method="post" novalidate>
<h3>{E(heading)}</h3><input type="hidden" name="page" value="{E(page_name)}"><div class="hp" aria-hidden="true"><label>Company <input name="company" tabindex="-1" autocomplete="off"></label></div>
<div class="form__row"><div class="field"><label for="f-name">Name <i>*</i></label><input id="f-name" name="name" required autocomplete="name"></div>
<div class="field"><label for="f-phone">Phone <i>*</i></label><input id="f-phone" name="phone" type="tel" required pattern="[0-9 +()\\-]{{7,20}}" autocomplete="tel"></div></div>
<div class="form__row"><div class="field"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
<div class="field"><label for="f-loc">District &amp; state</label><input id="f-loc" name="location" autocomplete="address-level2"></div></div>
<div class="form__row"><div class="field"><label for="f-crop">Crop</label><input id="f-crop" name="crop"></div>
<div class="field"><label for="f-qty">Area / quantity</label><input id="f-qty" name="quantity" placeholder="e.g. 1 acre, 500 trays"></div></div>
<div class="field"><label for="f-prod">Product interest</label><select id="f-prod" name="product">{o}</select></div>
<div class="field"><label for="f-msg">Message <i>*</i></label><textarea id="f-msg" name="message" required placeholder="Site, timeline, anything we should know"></textarea></div>
<div class="btn-row"><button class="btn btn--green" type="submit">Send enquiry {ICON["arrow"]}</button><button class="btn btn--wa js-wa" type="button">{ICON["wa"]} Send on WhatsApp</button></div>
<p class="form__status" role="status" aria-live="polite"></p><p class="form__note">We reply within one business day. Your details are used only to answer this enquiry.</p></form>'''


def cta(title='Tell us the crop. <em>We’ll build the sky.</em>', video='sunrise'):
    return f'''<section class="section--tight"><div class="wrap"><div class="cta rv"><video data-bg autoplay muted loop playsinline preload="none" poster="{{r}}assets/video/{video}.jpg"><source src="{{r}}assets/video/{video}.mp4" type="video/mp4"></video>
<span class="eyebrow">Next step</span><h2>{title}</h2><p class="lede">Send your crop, plot size and location. You’ll get a written specification with the reasoning behind every choice, not a price list.</p>
<div class="btn-row"><a class="btn btn--primary" href="{{r}}contact.html">Request a specification {ICON["arrow"]}</a><a class="btn btn--ghost" href="https://wa.me/{WA}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp us</a></div></div></div></section>'''


STEPS = [('Consult', 'We map crop, climate zone, plot geometry and budget before quoting anything.'),
         ('Specify', 'Exact grades, cavity counts, shade factors, micron and GSM, documented in writing.'),
         ('Supply', 'Batch-inspected goods dispatched with records against your specification.'),
         ('Support', 'Installation guidance and agronomic follow-up through the first crop cycle.')]
REASONS = [('doc', 'Specification, not guesswork', 'Every quote carries the technical basis for the choice: shade factor, GSM, micron, cavity volume. You can audit the reasoning.'),
           ('cal', 'Season-aware logistics', 'Nursery timing is unforgiving. We hold buffer stock through transplanting windows so your schedule survives ours.'),
           ('trace', 'Batch traceability', 'Material grade, UV package and production lot are recorded per dispatch. If a roll underperforms, we can trace it.'),
           ('map', 'Eastern India depth', 'Bengal, Assam, Bihar, Jharkhand, Odisha. We know these soils, these monsoons and these transport routes first-hand.')]
QUOTES = [('They talked us out of the cheaper 50% net and specified 75% for our gerbera house. First season under it, flower quality held through May. That advice was worth more than the discount.', 'Debashis Roy', 'Floriculture Unit · Nadia, West Bengal'),
          ('We run 200,000 plugs a cycle. The trays hold up to repeated automated filling without warping, and they arrive when the schedule says. That reliability is the whole business for us.', 'Meera Krishnan', 'Commercial Nursery · Ranchi, Jharkhand'),
          ('The polyhouse went up on schedule and the accessory list was complete. No site stoppages hunting for a clamp size. Rare in this trade.', 'Arnab Sengupta', 'Protected Cultivation Project · Siliguri')]
INDUSTRIES = [('Protected cultivation', 'Polyhouse and greenhouse builds with climate control.', 'projects/site-05'),
              ('Commercial farming', 'Multi-acre vegetable and fruit production.', 'p/agro-shade-nets-g2'),
              ('Nursery & propagation', 'Plug production, saplings and grafting units.', 'p/seedling-trays-g1'),
              ('Floriculture', 'Gerbera, Dutch rose and cut-flower houses.', 'p/rose-bud-nets-g2'),
              ('Government & research', 'Scheme-linked supply, universities, research stations.', 'projects/site-06'),
              ('Urban & landscape', 'Rooftop farms, living walls and terrace gardens.', 'p/vertical-gardening-hero')]
NOTES = [('Guide', 'Choosing shade factor by crop and latitude', 'Why 50% is the default, and why the default is usually wrong for Eastern India.', 'agro-shade-nets', 'blog-shade-factor'),
         ('Technical', 'Cocopeat EC: what buffering actually fixes', 'Sodium, potassium, and the reason your unwashed block stunted the crop.', 'cocopeat-blocks', 'blog-cocopeat-ec'),
         ('Field note', 'Lateral length limits on undulating plots', 'When to switch from 12 mm to 16 mm, and when to re-zone instead.', 'irrigation-systems', 'blog-drip'),
         ('Guide', 'Cavity count and the four-week rule', 'The trade-off between plugs per tray and media per cell, and the holding period that decides it.', 'seedling-trays', 'blog-cavity'),
         ('Technical', 'Insect mesh and the ventilation trap', 'Fitting 50 mesh to a structure sized for open vents trades whitefly for heat stress.', 'insect-nets', 'blog-mesh-vent'),
         ('Field note', 'Mulch film micron and the false economy', 'Why 25 micron on an eight-month crop costs more than 50 micron, in repair labour.', 'mulching-films', 'blog-micron')]


def note_cards(n):
    return ''.join(f'<a class="note rv" href="{{r}}products/{s}.html"><img src="{{r}}assets/img/p/{im}.webp" alt="" loading="lazy" width="640" height="400"><div><span class="pcard__tag">{t}</span><h3>{E(h)}</h3><p>{E(d)}</p><span class="link">Read the guide {ICON["arrow"]}</span></div></a>' for t, h, d, s, im in NOTES[:n])


def quotes():
    return ''.join(f'<figure class="quote rv"><span class="quote__mark" aria-hidden="true">“</span><blockquote>{E(q)}</blockquote><figcaption><span class="avatar" aria-hidden="true">{"".join(w[0] for w in n.split())}</span><span><b>{E(n)}</b>{E(o)}</span></figcaption></figure>' for q, n, o in QUOTES)


def steps():
    return ''.join(f'<div class="step rv"><h3>{t}</h3><p>{d}</p></div>' for t, d in STEPS)


# ---------------- home ----------------
ICON.update({
    'leaf': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M5 19c0-8 5-14 15-15-1 10-7 15-15 15z"/><path d="M5 19 13 11"/></svg>',
    'users': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M16 14c2.8 0 5 2.2 5 5"/></svg>',
    'truck': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M2 6h12v10H2zM14 10h4l4 3v3h-8z"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/></svg>',
})
SLIDES = [('Your farm, under <em>better skies.</em>', 'Turnkey polyhouses, shade-net houses and everything that grows beneath them, specified for Eastern India’s heat, monsoon and soil.'),
          ('Polyhouses built for <em>Bengal’s monsoon.</em>', 'Pre-galvanised frames engineered to your site’s wind load, with ventilation that keeps May workable.'),
          ('From seed tray <em>to harvest.</em>', 'Seedling trays, cocopeat, shade nets, drip and mulch, specified together and shipped together.')]
SPOT = ['polyhouse-systems', 'greenhouse-systems', 'greenhouse-accessories', 'insect-nets', 'agro-shade-nets', 'irrigation-systems', 'grow-bags']


def scard(p):
    return f'<a class="scard" href="{{r}}products/{p["slug"]}.html"><img src="{{r}}{img(p["slug"])}" alt="" loading="lazy" width="300" height="400"><span class="go" aria-hidden="true">{ICON["arrow"]}</span><div class="scard__b"><span class="scard__tag">{E(CAT[p["category"]][1])}</span><h3>{E(p["name"])}</h3><p>{E(short(p))}</p></div></a>'


def mcard(p):
    return f'<a class="mcard" href="{{r}}products/{p["slug"]}.html"><h3>{E(p["name"])}</h3><span class="go" aria-hidden="true">{ICON["arrow"]}</span><p>{E(short(p))}</p><img src="{{r}}{img(p["slug"])}" alt="" loading="lazy" width="260" height="160"></a>'


def home():
    ticker = ''.join(f'<span>{E(BY[s]["name"])}</span>' for s in ORDER) * 2
    slides = ''.join(f'<div class="slide{" on" if i == 0 else ""}"><{"h1" if i == 0 else "p"} class="h1">{h}</{"h1" if i == 0 else "p"}><p class="hero__sub">{sub}</p></div>' for i, (h, sub) in enumerate(SLIDES))
    dots = ''.join(f'<button type="button" aria-label="Show headline {i + 1}"></button>' for i in range(len(SLIDES)))
    arrows = f'<div class="arrows"><button type="button" aria-label="Previous">{ICON["arrow"]}</button><button type="button" aria-label="Next">{ICON["arrow"]}</button></div>'
    quotes_html = quotes()
    body = f'''
<section class="hero hero-pin"><div class="hero__media"><video data-bg autoplay muted loop playsinline preload="auto" poster="assets/video/hero-drone.jpg"><source src="assets/video/hero-drone.mp4" type="video/mp4"></video></div>
<div class="wrap hero__in hero__content" style="padding-bottom:11rem"><span class="hero__kicker"><b>Since 2016</b> Polyhouses · Shade nets · Growing media</span>
<div class="slides">{slides}</div>
<div class="btn-row"><a class="btn btn--primary" href="contact.html">Plan my polyhouse {ICON["arrow"]}</a><a class="btn btn--ghost" href="products.html">Explore products</a></div>
<div class="dots">{dots}</div></div></section>

<section class="sol" data-carousel aria-labelledby="sol-h"><div class="sol__in">
<div class="rv" data-a="left"><span class="eyebrow">What we supply</span><h2 id="sol-h">Solutions for every <em>stage of the crop.</em></h2><p class="lede" style="font-size:1rem">Nineteen product lines, specified to work together.</p><a class="btn btn--green" href="products.html">Explore all products {ICON["arrow"]}</a>{arrows}</div>
<div class="track" tabindex="0" aria-label="Products">{"".join(scard(BY[s]) for s in ORDER)}</div></div></section>

<div class="ticker" aria-hidden="true"><div class="ticker__track">{ticker}</div></div>

<section class="section"><div class="wrap intro">
<div class="rv" data-a="left"><span class="eyebrow">Who we are</span><h2>We build the sky <em>over your crop.</em></h2>
<p class="lede">GreenLeap Enterprises supplies the physical systems modern Indian growers depend on, and we specify them against the crop, not the price list.</p>
<p>Most agri-input suppliers sell from stock. We start with the question that actually decides yield: what is being grown, under what light, in what climate, at what scale? A 50% shade factor will cook a crop that needed 75%. Getting that right is the difference between a good season and a written-off one.</p>
<ul class="ticks"><li>Turnkey polyhouse and shade-net house builds, survey to handover</li><li>Propagation, protection, growing media and field systems in one order</li><li>Written specification and batch records on every dispatch</li></ul>
<a class="btn btn--green" href="about.html">Our story {ICON["arrow"]}</a></div>
<div class="intro__media rv" data-a="right"><img data-speed="-.06" src="assets/img/projects/site-06.webp" alt="Aerial view of a white multi-span polyhouse in green farmland" loading="lazy" width="900" height="900"><img data-speed=".1" src="assets/img/projects/site-05.webp" alt="Leafy crop rows inside a polyhouse" loading="lazy" width="700" height="700"><div class="intro__badge"><strong>10</strong>years in<br>the field</div></div>
</div></section>

<div class="strip">
<div class="rv"><span class="ic">{ICON["leaf"]}</span><span><strong data-count="19">19</strong>Product lines</span></div>
<div class="rv"><span class="ic">{ICON["users"]}</span><span><strong data-count="1500" data-suffix="+">1,500+</strong>Growers supplied</span></div>
<div class="rv"><span class="ic">{ICON["map"]}</span><span><strong data-count="9">9</strong>States served</span></div>
<div class="rv"><span class="ic">{ICON["truck"]}</span><span><strong data-count="98" data-suffix="%">98%</strong>On-time dispatch</span></div></div>

<section class="section"><div class="wrap"><div class="spot">
<div class="rv" data-a="left"><span class="eyebrow">Protected cultivation</span><h2>Polyhouses made for <em>Eastern India.</em></h2>
<p class="lede">Humidity that punishes poor drainage, pre-monsoon squalls that flatten light structures, light that makes borrowed shade factors wrong. We design the structure, the netting and the irrigation against your site, then build it.</p>
<div class="btn-row" style="margin-top:1.8rem"><a class="btn btn--green" href="products/polyhouse-systems.html">Polyhouse systems {ICON["arrow"]}</a><a class="btn btn--line" href="contact.html">Book a site visit</a></div></div>
<div class="spot__img rv" data-a="clip" data-speed="-.08"><video data-bg autoplay muted loop playsinline preload="none" poster="assets/video/polyhouse-interior.jpg" aria-label="Moving down the aisle of a polyhouse"><source src="assets/video/polyhouse-interior.mp4" type="video/mp4"></video></div></div>
<div class="mcards rv"><div class="mcards__t">{"".join(mcard(BY[s]) for s in SPOT)}{"".join(mcard(BY[s]).replace('<a class="mcard"', '<a class="mcard" aria-hidden="true" tabindex="-1"') for s in SPOT)}</div></div></div></section>

<section class="vband" aria-labelledby="ph-h"><video data-bg autoplay muted loop playsinline preload="none" poster="assets/video/polyhouse-aerial.jpg"><source src="assets/video/polyhouse-aerial.mp4" type="video/mp4"></video>
<div class="wrap on-dark"><span class="eyebrow">How a build runs</span><h2 id="ph-h">From an empty plot to a <em>standing crop.</em></h2>
<p class="lede" style="color:rgba(246,241,231,.82)">Four stages, none skipped, whether it’s fifty trays or a two-hectare polyhouse.</p>
<div class="steps">{steps()}</div></div></section>

<section class="section section--dark"><div class="wrap">
<div class="head"><div class="rv"><span class="eyebrow">Why GreenLeap</span><h2>Four reasons <em>growers stay.</em></h2></div></div>
<div class="grid-4">{''.join(f'<div class="card rv" data-a="zoom"><div class="card__ico">{ICON[i]}</div><h3>{t}</h3><p>{d}</p></div>' for i, t, d in REASONS)}</div>
</div></section>

<section class="section"><div class="wrap">
<div class="head"><div class="rv"><span class="eyebrow">Where our systems work</span><h2>Built for the <em>sector you grow in.</em></h2><p class="lede">The same shade net behaves differently over a tea garden than over a rose house. We specify against the sector.</p></div></div>
<div class="grid-3">{''.join(f'<div class="ind rv" data-speed="{(-.04, .03, -.02)[INDUSTRIES.index((t, d, im)) % 3]}"><img src="assets/img/{im}.webp" alt="" loading="lazy" width="600" height="400"><div><h3>{t}</h3><p>{d}</p></div></div>' for t, d, im in INDUSTRIES)}</div>
</div></section>

<section class="section section--sand"><div class="wrap">
<div class="head"><div class="rv"><span class="eyebrow">From our sites</span><h2>Structures standing <em>in the field.</em></h2><p class="lede">Polyhouses and shade-net houses we’ve supplied and built, photographed on site.</p></div><a class="btn btn--line" href="gallery.html">Full gallery {ICON["arrow"]}</a></div>
<div class="proj">
<figure class="rv" data-a="clip" data-speed="0.05"><img src="assets/img/projects/site-03.webp" alt="Row of white tunnel polyhouses under a blue sky" loading="lazy"><figcaption>Multi-span polyhouse</figcaption></figure>
<figure class="rv" data-a="clip" data-speed="-0.05"><img src="assets/img/projects/site-01.webp" alt="Shade net being fitted over a steel frame" loading="lazy"><figcaption>Shade-net house</figcaption></figure>
<figure class="rv" data-a="clip" data-speed="0.05"><img src="assets/img/projects/site-07.webp" alt="Leafy vegetables growing in a polyhouse" loading="lazy"><figcaption>Leafy greens</figcaption></figure>
<figure class="rv tall" data-a="clip" data-speed="-0.05"><video data-bg autoplay muted loop playsinline preload="none" poster="assets/video/site-walkthrough.jpg" aria-label="Walkthrough of a working polyhouse"><source src="assets/video/site-walkthrough.mp4" type="video/mp4"></video><figcaption>Site walkthrough</figcaption></figure>
<figure class="rv" data-a="clip" data-speed="0.05"><img src="assets/img/projects/site-04.webp" alt="Galvanised polyhouse frame before covering" loading="lazy"><figcaption>Frame erection</figcaption></figure>
<figure class="rv" data-a="clip" data-speed="-0.05"><img src="assets/img/projects/site-08.webp" alt="Potted crop on ground cover inside a polyhouse" loading="lazy"><figcaption>Pot culture</figcaption></figure>
</div></div></section>

<section class="tband"><div class="wrap"><span class="eyebrow" style="justify-content:center">Client feedback</span><h2>Growers across Eastern India <em>tell us why they stay.</em></h2></div>
<div class="marq"><div class="marq__t">{quotes_html}{quotes_html.replace('<figure class="quote rv"', '<figure class="quote" aria-hidden="true"')}{quotes_html.replace('<figure class="quote rv"', '<figure class="quote" aria-hidden="true"')}{quotes_html.replace('<figure class="quote rv"', '<figure class="quote" aria-hidden="true"')}</div></div></section>

<section class="section section--sand"><div class="wrap">
<div class="head"><div class="rv"><span class="eyebrow">From the field</span><h2>Notes <em>&amp; guidance.</em></h2><p class="lede">The specification decisions that make or break a season.</p></div><a class="btn btn--line" href="blog.html">All notes {ICON["arrow"]}</a></div>
<div class="grid-3">{note_cards(3)}</div></div></section>
{cta()}'''
    page('index.html', 'GreenLeap | Polyhouse, Shade Net & Cocopeat Supplier, Kolkata', 'Turnkey polyhouses, shade nets, seedling trays, cocopeat and irrigation for growers across Eastern India. Specified against your crop. Kolkata, since 2016.', body, 'index.html')


# ---------------- product pages ----------------
def product(p):
    s = p['slug']
    key, label = CAT[p['category']]
    hero_img = img(s)
    sec = []
    nav = []
    if p.get('overview'):
        o = p['overview']; nav.append(('overview', 'Overview'))
        side = gallery(p)[0][0] if gallery(p) else hero_img
        sec.append(f'<section class="section" id="overview"><div class="wrap split"><div class="rv"><span class="eyebrow">Overview</span><h2>{E(o["h"])}</h2><div class="prose">{"".join(f"<p>{E(x)}</p>" for x in o["p"])}</div></div><div class="ov-img rv" data-a="clip"><img src="{{r}}{side}" alt="{E(p["name"])} in use" loading="lazy" width="700" height="770"></div></div></section>')
    if p.get('features'):
        f = p['features']; nav.append(('features', 'Features'))
        sec.append(f'<section class="section section--sand" id="features"><div class="wrap"><div class="head"><div><span class="eyebrow">Features</span><h2>{E(f["h"])}</h2></div></div><div class="grid-3">{"".join(f"<div class=\"card rv\"><span class=\"num\">0{i + 1}</span><h3>{E(h)}</h3><p>{E(d)}</p></div>" for i, (h, d) in enumerate(f["items"]))}</div></div></section>')
    if p.get('specs'):
        sp = p['specs']; nav.append(('specs', 'Specifications'))
        t = sp['table']
        table = ''
        if t:
            table = '<div class="tbl-wrap rv"><table><thead><tr>' + ''.join(f'<th scope="col">{E(c)}</th>' for c in t[0]) + '</tr></thead><tbody>' + ''.join('<tr class="rv">' + ''.join(f'<td>{E(c)}</td>' for c in row) + '</tr>' for row in t[1:]) + '</tbody></table></div>'
        notes = sp['notes']
        lede = f'<p class="lede">{E(notes[0])}</p>' if notes else ''
        after = ''.join(f'<p class="note-s">{E(n)}</p>' for n in notes[1:])
        lists = ''.join(f'<div class="card rv"><h3>{E(h)}</h3><ul>{"".join(f"<li>{E(x)}</li>" for x in items)}</ul></div>' for h, items in sp['lists'] if items)
        sec.append(f'<section class="section" id="specs"><div class="wrap"><div class="head"><div><span class="eyebrow">Specifications</span><h2>{E(sp["h"])}</h2>{lede}</div></div>{table}{after}<div class="speclists">{lists}</div></div></section>')
    if p.get('advantages'):
        a = p['advantages']; nav.append(('advantages', 'Advantages'))
        items = ''
        for x in a['items']:
            first, _, rest = x.partition('. ')
            items += f'<li class="rv"><b>{E(first)}.</b> {E(rest)}</li>' if rest else f'<li class="rv">{E(x)}</li>'
        apps = ''
        if p.get('applications'):
            apps = f'<div style="margin-top:3.5rem"><span class="eyebrow">Applications</span><h3 style="font-size:1.8rem">{E(p["applications"]["h"])}</h3><div class="tags">{"".join(f"<span class=\"rv\" data-a=\"zoom\">{E(x)}</span>" for x in p["applications"]["tags"])}</div></div>'
        sec.append(f'<section class="section section--dark" id="advantages"><div class="wrap"><div class="head"><div><span class="eyebrow">Advantages</span><h2>{E(a["h"])}</h2>{f"<p class=lede>{E(a["lede"])}</p>" if a["lede"] else ""}</div></div><ul class="adv">{items}</ul>{apps}</div></section>')
    g = gallery(p)
    if len(g) > 1:
        nav.append(('gallery', 'Gallery'))
        sec.append(f'<section class="section" id="gallery"><div class="wrap"><div class="head"><div><span class="eyebrow">Gallery</span><h2>In the field</h2></div></div><div class="gal">{"".join(f"<a class=\"rv\" data-a=\"zoom\" href=\"{{r}}{src}\" data-lb><img src=\"{{r}}{src}\" alt=\"{E(cap)}\" loading=\"lazy\"><span>{E(cap)}</span></a>" for src, cap in g)}</div></div></section>')
    if p.get('faq'):
        nav.append(('faq', 'FAQ'))
        sec.append(f'<section class="section section--sand" id="faq"><div class="wrap"><div class="head"><div><span class="eyebrow">FAQ</span><h2>Common questions</h2></div></div><div class="faq">{"".join(f"<details class=\"rv\"><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in p["faq"])}</div></div></section>')
    nav.append(('enquiry', 'Enquire'))
    opts = (p.get('options') or []) + ['Not sure, please advise']
    opts = list(dict.fromkeys(x for x in opts if not x.lower().startswith('not sure'))) + ['Not sure, please advise']
    sec.append(f'''<section class="section" id="enquiry"><div class="wrap form-wrap"><div class="rv"><span class="eyebrow">Enquiry</span><h2>Request a <em>specification.</em></h2><p class="lede">Send the crop, the volume and the timeline. You’ll get a written recommendation with the reasoning behind it.</p>
<ul class="contact-list"><li><span class="card__ico">{ICON["phone"]}</span><span><b>Call</b><a href="tel:{PHONE_T}">{PHONE}</a></span></li><li><span class="card__ico">{ICON["clock"]}</span><span><b>Hours</b>Mon–Fri 10:00–19:00 · Sat 10:00–16:00</span></li></ul></div>{enquiry_form(p["name"], opts, "Enquire about " + p["name"])}</div></section>''')
    rel = [BY[x] for x in p.get('related', []) if x in BY][:4]
    if rel:
        sec.append(f'<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">Specified alongside</span><h2>Often in the <em>same order.</em></h2></div></div><div class="pgrid">{"".join(pcard(x) for x in rel)}</div></div></section>')
    facts = ''.join(f'<span>{E(x)}</span>' for x in p.get('facts', [])[:5])
    v = PRODUCT_VIDEO.get(s)
    media = f'<video data-bg autoplay muted loop playsinline preload="auto" poster="{{r}}assets/video/{v}.jpg"><source src="{{r}}assets/video/{v}.mp4" type="video/mp4"></video>' if v else f'<img src="{{r}}{hero_img}" alt="" width="1600" height="900" fetchpriority="high">'
    body = f'''<section class="phero hero-pin">{media}<div class="wrap hero__content">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{{r}}index.html">Home</a><span aria-hidden="true">/</span><a href="{{r}}products.html">Products</a><span aria-hidden="true">/</span><span>{E(p["name"])}</span></nav>
<span class="eyebrow">{E(label)}</span><h1>{E(p["name"])}</h1><p class="lede">{E(p["lede"])}</p>
<div class="btn-row" style="margin-top:2rem"><a class="btn btn--primary" href="#enquiry">Request a quote {ICON["arrow"]}</a><a class="btn btn--ghost" href="https://wa.me/{WA}?text={E("Hello GreenLeap, I'd like a quote for " + p["name"])}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp</a></div>
<div class="facts">{facts}</div></div></section>
<nav class="pnav" aria-label="On this page"><div class="wrap"><ul>{"".join(f'<li><a href="#{i}">{l}</a></li>' for i, l in nav)}</ul></div></nav>
{"".join(sec)}<div class="lb" role="dialog" aria-modal="true" aria-label="Image viewer"><button type="button" aria-label="Close">&times;</button><img alt=""></div>'''
    page(f'products/{s}.html', p['title'] + ' | GreenLeap', p['desc'] or p['lede'], body, solid=False, image=hero_img)


def products_hub():
    body = f'''<section class="phero hero-pin"><video data-bg autoplay muted loop playsinline preload="auto" poster="{{r}}assets/video/shadenet-aerial.jpg"><source src="{{r}}assets/video/shadenet-aerial.mp4" type="video/mp4"></video><div class="wrap hero__content">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{{r}}index.html">Home</a><span aria-hidden="true">/</span><span>Products</span></nav>
<span class="eyebrow">Products</span><h1>Everything between <em>seed and harvest.</em></h1><p class="lede">Structures, netting, propagation, growing media and field systems, specified to work together.</p></div></section>
<section class="section section--sand"><div class="wrap">{product_grid()}</div></section>{cta()}'''
    page('products.html', 'Products | Polyhouse, Shade Nets, Seedling Trays, Cocopeat | GreenLeap', 'Browse all 19 GreenLeap product lines: polyhouse and greenhouse systems, shade and insect nets, seedling trays, cocopeat, irrigation, mulch and ground cover.', body, 'products.html')


# ---------------- inner pages ----------------
def phero(title, lede, crumb, media):
    m = f'<video data-bg autoplay muted loop playsinline preload="auto" poster="{{r}}assets/video/{media}.jpg"><source src="{{r}}assets/video/{media}.mp4" type="video/mp4"></video>' if not media.startswith('img:') else f'<img src="{{r}}assets/img/{media[4:]}.webp" alt="" fetchpriority="high">'
    return f'<section class="phero hero-pin">{m}<div class="wrap hero__content"><nav class="crumbs" aria-label="Breadcrumb"><a href="{{r}}index.html">Home</a><span aria-hidden="true">/</span><span>{crumb}</span></nav><span class="eyebrow">{crumb}</span><h1>{title}</h1><p class="lede">{lede}</p></div></section>'


def about():
    fams = [('Propagation', 'Seedling trays, root trainers, cocopeat blocks and discs, grow bags. Where the crop starts.'),
            ('Protection', 'Shade, insect, anti-hail, sericulture and specialty netting. Light, pests and impact.'),
            ('Structures', 'Polyhouse and greenhouse systems with the full accessory line, designed against your site.'),
            ('Field & ground', 'Drip and sprinkler irrigation, mulch films, ground cover. Water in, weeds out.')]
    sectors = 'Commercial Farming,Nursery & Propagation,Protected Cultivation,Horticulture,Floriculture,Orchards & Fruit,Tea & Plantation,Forestry & Agroforestry,Sericulture,Organic Farming,Hydroponics,Urban & Rooftop Farming,Landscape & Green Walls,Government & Institutional,Agricultural Research,Cooperative Societies'.split(',')
    body = phero('Specified against the <em>crop,</em> not the price list.', 'GreenLeap Enterprises has supplied the physical layer between seed and harvest to growers across Eastern India since 2016.', 'About', 'img:projects/site-03') + f'''
<section class="section"><div class="wrap split"><div class="rv"><span class="eyebrow">Our position</span><h2>Most agri-input suppliers <em>sell from stock.</em></h2></div>
<div class="prose rv"><p>We start with the question that actually decides the season: what is being grown, under what light, in what climate, at what scale?</p>
<p>It sounds obvious. It is not what usually happens. A grower calls asking for shade net and is asked how many square metres and which colour. Nobody asks what the crop is. So they get 50% because 50% is what moves, and their gerbera cooks in May. The net was not defective. The specification was never made.</p>
<p>GreenLeap exists because that gap is expensive and avoidable. A 50-cavity tray and a 104-cavity tray are not interchangeable. A 25 micron mulch film on an eight-month crop is a false economy you pay for in mid-season repair. An insect net at 50 mesh on an under-ventilated polyhouse trades whitefly for heat stress.</p>
<p>So we do the unglamorous thing: we ask questions before quoting, we put the technical basis in writing, and we tell growers when the cheaper option is the right one, and when it is not.</p></div></div></section>
<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">What we supply</span><h2>Four families <em>of system.</em></h2><p class="lede">Each built to work with the others. Most projects touch at least three.</p></div><a class="btn btn--line" href="products.html">Browse products {ICON["arrow"]}</a></div>
<div class="grid-4">{"".join(f'<div class="card rv"><span class="num">0{i + 1}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate(fams))}</div></div></section>
<section class="vband"><video data-bg autoplay muted loop playsinline preload="none" poster="assets/video/hero-drone.jpg"><source src="assets/video/hero-drone.mp4" type="video/mp4"></video><div class="wrap on-dark"><span class="eyebrow">How we work</span><h2>Four stages, <em>no skipping.</em></h2><p class="lede" style="color:rgba(246,241,231,.82)">This applies on a fifty-tray order as much as on a two-hectare build.</p><div class="steps">{steps()}</div></div></section>
<section class="section"><div class="wrap split"><div class="rv"><span class="eyebrow">Where we work</span><h2>Eastern India, <em>in depth.</em></h2>
<div class="prose"><p>Bengal, Assam, Bihar, Jharkhand, Odisha. We know these soils, these monsoons and these transport routes first-hand.</p>
<p>Regional knowledge is not a marketing line in this trade. Eastern India has a humidity profile that punishes poor drainage, a pre-monsoon squall season that takes under-engineered structures, and a light regime that makes shade factors imported from Maharashtra or Karnataka simply wrong.</p>
<p>We ship across India and are glad to. But when a grower in Nadia, Jorhat or Ranchi describes a problem, we have usually seen it, and that shortens the distance between the call and the right answer.</p></div></div>
<div class="ov-img rv"><video data-bg autoplay muted loop playsinline preload="none" poster="assets/video/site-walkthrough.jpg" aria-label="Walkthrough inside a GreenLeap polyhouse" style="width:100%;aspect-ratio:4/5;object-fit:cover"><source src="assets/video/site-walkthrough.mp4" type="video/mp4"></video></div></div></section>
<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">Who we supply</span><h2>Sixteen sectors, <em>one standard.</em></h2></div></div><div class="tags">{"".join(f"<span class=\"rv\" data-a=\"zoom\">{E(x)}</span>" for x in sectors)}</div></div></section>
<section class="section"><div class="wrap"><div class="grid-4">
<div class="card"><div class="card__ico">{ICON["pin"]}</div><h3>Registered office</h3><p>{E(ADDRESS)}</p></div>
<div class="card"><div class="card__ico">{ICON["phone"]}</div><h3>Call</h3><p><a href="tel:{PHONE_T}">{PHONE}</a></p></div>
<div class="card"><div class="card__ico">{ICON["clock"]}</div><h3>Hours</h3><p>Mon–Fri 10:00–19:00<br>Sat 10:00–16:00<br>Sunday closed</p></div>
<div class="card"><div class="card__ico">{ICON["doc"]}</div><h3>GST</h3><p>{GST}</p></div></div></div></section>{cta()}'''
    page('about.html', 'About GreenLeap | Agri Infrastructure, Kolkata', 'GreenLeap Enterprises supplies polyhouses, netting, propagation and field systems across Eastern India, specified against the crop since 2016.', body, 'about.html')


def quality():
    fails = [('Net shreds in season two', 'Material quality', 'Under-specified UV package, or installed slack and abrading'),
             ('Insect net “does not work”', 'Mesh count', 'Unsealed perimeter: pests walk around it'),
             ('Drip emitters block', 'Emitter quality', 'Filtration wrong for the water source'),
             ('Seedlings stunt in cocopeat', 'Media quality', 'Unbuffered pith stripping calcium from the feed'),
             ('Trays crack early', 'Plastic grade', 'Flexing at extraction: wrong taper for the media'),
             ('Mulch film tears mid-season', 'Film quality', 'Micron too low for the crop duration'),
             ('Green wall dies bottom-up', 'Plant selection', 'Unzoned irrigation: bottom drowns, top starves'),
             ('Polyhouse fails in a squall', 'Frame steel', 'Foundation and bracing not designed to site wind load')]
    faq = [('Are you ISO certified?', 'We are not going to claim certifications we do not hold. What we can tell you is exactly what our quality process is: material grade and UV package recorded per batch, batch and lot documented on every dispatch, and test data supplied with the goods where the product has a testable parameter such as cocopeat EC. If a certification is a procurement requirement for you, tell us at enquiry stage and we will be straight about whether we meet it.'),
           ('What does “batch traceability” actually mean here?', 'That the material grade, UV stabiliser package and production lot are recorded against your dispatch. If a roll of net embrittles early or a batch of cocopeat reads high on EC, we can trace which lot it came from and what else went out from it. It is the thing that makes a supplier accountable after the invoice is paid.'),
           ('Do you supply test data with the goods?', 'Where the product has a meaningful testable parameter, yes, cocopeat EC and pH being the clearest example. For products where the specification is dimensional or material-grade based, such as tray cavity count or net shade factor, you get the batch record and the declared grade.'),
           ('What happens if something underperforms?', 'Tell us early and specifically. With the batch record we can check what was supplied against what was specified. If we specified it wrong, that is on us and we will say so. If the product is off-spec, we trace the lot. If the installation is the problem, we will tell you that too, because a replacement roll will not fix an installation failure.'),
           ('How do you handle specification disputes?', 'By having written the specification down in the first place. Every quote carries the technical basis for the choice, so there is a documented record of what was recommended and why.')]
    body = phero('Quality is a <em>record,</em> not a claim.', 'Written specification, batch traceability, and honesty about what we can evidence, and what we cannot.', 'Quality', 'img:p/quality-hero') + f'''
<section class="section"><div class="wrap split"><div class="rv"><span class="eyebrow">The premise</span><h2>What did we sell you <em>six months ago?</em></h2></div>
<div class="prose rv"><p>Every supplier in this trade says their products are high quality. What distinguishes suppliers is whether they can tell you what they sold you six months later.</p>
<p>We write the specification down before we quote, so there is a record of what was recommended and why. We record material grade, UV package and production lot against every dispatch, so a problem can be traced rather than argued about. And we supply test data where the product has a testable parameter, and say plainly when it does not.</p></div></div></section>
<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">In practice</span><h2>What we <em>actually do.</em></h2></div></div><div class="grid-2">
<div class="card rv"><h3>Before dispatch</h3><ul class="ticks"><li>Specification written and agreed before quotation</li><li>Material grade and UV package confirmed against the spec</li><li>Batch and production lot recorded per consignment</li><li>Dimensional and visual inspection on incoming stock</li><li>EC and pH data captured where the product has it</li></ul></div>
<div class="card rv"><h3>With the goods</h3><ul class="ticks"><li>Batch record supplied with the dispatch</li><li>Test data where a testable parameter exists</li><li>Declared grade stated explicitly, not implied</li><li>Installation guidance for products that fail at install</li><li>A named contact who knows what you ordered</li></ul></div></div></div></section>
<section class="section"><div class="wrap"><div class="head"><div><span class="eyebrow">Where products fail</span><h2>Honest <em>failure modes.</em></h2><p class="lede">Most quality complaints in this trade are not manufacturing defects. Knowing the real failure mode is what prevents it.</p></div></div>
<div class="tbl-wrap rv"><table><thead><tr><th scope="col">Symptom</th><th scope="col">Usually blamed on</th><th scope="col">Actual cause</th></tr></thead><tbody>{"".join(f"<tr class=\"rv\"><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in fails)}</tbody></table></div>
<p class="note-s">This table is why we ask questions before quoting. Nearly every row is a specification or installation failure that a conversation would have prevented.</p></div></section>
<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">FAQ</span><h2>Common questions</h2></div></div><div class="faq">{"".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq)}</div></div></section>{cta('Ask us what we <em>can evidence.</em>')}'''
    page('quality.html', 'Quality | Specification & Batch Traceability | GreenLeap', 'How GreenLeap handles quality: written specification, batch traceability and honest failure modes.', body, 'quality.html')


def gallery_page():
    items = []
    proj = [('site-03', 'Multi-span polyhouse'), ('site-06', 'Polyhouse in farmland'), ('site-01', 'Shade-net house'), ('site-02', 'Shade structure'),
            ('site-04', 'Frame erection'), ('site-05', 'Leafy greens'), ('site-07', 'Crop under cover'), ('site-08', 'Pot culture')]
    for f, cap in proj:
        items.append((f'assets/img/projects/{f}.webp', cap, 'structures sites'))
    for p in PRODUCTS:
        key = CAT[p['category']][0]
        for src, cap in gallery(p):
            items.append((src, cap, key))
    pills = [('all', 'All'), ('sites', 'Our sites'), ('structures', 'Structures'), ('netting', 'Netting'), ('propagation', 'Propagation'), ('media', 'Growing Media'), ('field', 'Field & Ground'), ('urban', 'Urban')]
    pill = ''.join(f'<button type="button" data-f="{k}" aria-pressed="{str(k == "all").lower()}">{l}</button>' for k, l in pills)
    gal = ''.join(f'<a class="rv" data-a="zoom" href="{{r}}{s}" data-lb data-cat="{c}"><img src="{{r}}{s}" alt="{E(cap)}" loading="lazy"><span>{E(cap)}</span></a>' for s, cap, c in items)
    body = phero('Products <em>in the field.</em>', 'Structures we’ve built and products at work on farms, nurseries and estates.', 'Gallery', 'polyhouse-aerial') + f'''
<section class="section section--tight"><div class="wrap"><div class="grid-2">
<figure class="ind rv" style="min-height:420px;margin:0"><video data-bg autoplay muted loop playsinline preload="none" poster="{{r}}assets/video/site-walkthrough.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2" aria-label="Walkthrough inside a working polyhouse"><source src="{{r}}assets/video/site-walkthrough.mp4" type="video/mp4"></video><div><h3>Inside a working polyhouse</h3><p>Brinjal on grow-bag culture, under insect net and fogging.</p></div></figure>
<figure class="ind rv" style="min-height:420px;margin:0"><video data-bg autoplay muted loop playsinline preload="none" poster="{{r}}assets/video/seedlings.jpg" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2" aria-hidden="true"><source src="{{r}}assets/video/seedlings.mp4" type="video/mp4"></video><div><h3>Where the crop starts</h3><p>Plug trays and buffered cocopeat.</p></div></figure></div></div></section>
<section class="section" style="padding-top:0"><div class="wrap"><div class="filters" data-filter-group=".gal a" role="group" aria-label="Filter gallery">{pill}</div><div class="gal">{gal}</div></div></section>
<div class="lb" role="dialog" aria-modal="true" aria-label="Image viewer"><button type="button" aria-label="Close">&times;</button><img alt=""></div>{cta('Something here look like <em>your problem?</em>')}'''
    page('gallery.html', 'Gallery | Polyhouses & Products in the Field | GreenLeap', 'Photos of GreenLeap polyhouses, shade-net houses and products installed on farms and nurseries.', body, 'gallery.html')


def blog():
    body = phero('Notes <em>&amp; guidance.</em>', 'The specification decisions that decide the season, and the reasoning behind each one.', 'Blog', 'seedlings') + f'''
<section class="section"><div class="wrap"><div class="head"><div><span class="eyebrow">Where growers get caught</span><h2>Six decisions, <em>made well.</em></h2><p class="lede">Each note covers a decision we often see made badly, and links to the product page where the full detail lives.</p></div></div><div class="grid-3">{note_cards(6)}</div></div></section>{cta('Rather just <em>ask us?</em>')}'''
    page('blog.html', 'Notes & Guidance | Specifying Agri Infrastructure | GreenLeap', 'Practical guidance on shade factor, cocopeat EC, drip lateral length, tray cavity count, insect mesh and mulch micron.', body, 'blog.html')


def contact():
    q = 'GreenLeap Enterprises, 13 Ustad Amir Khan Sarani, New Alipore, Kolkata 700053'
    body = phero('Tell us about <em>the crop.</em>', 'Send the crop, the plot size and the location. You’ll get a written specification with the reasoning, not a price list.', 'Contact', 'img:projects/site-06') + f'''
<section class="section" id="enquiry"><div class="wrap form-wrap"><div class="rv"><span class="eyebrow">Reach us</span><h2>A person reads <em>every enquiry.</em></h2><p class="lede">Crop, area, district and timeline are the four details that matter most. We reply within one business day.</p>
<ul class="contact-list"><li><span class="card__ico">{ICON["pin"]}</span><span><b>Visit</b>{E(ADDRESS)}</span></li><li><span class="card__ico">{ICON["phone"]}</span><span><b>Call</b><a href="tel:{PHONE_T}">{PHONE}</a></span></li><li><span class="card__ico">{ICON["wa"]}</span><span><b>WhatsApp</b><a href="https://wa.me/{WA}" target="_blank" rel="noopener">Quickest for a photo of a crop or site</a></span></li><li><span class="card__ico">{ICON["clock"]}</span><span><b>Hours</b>Mon–Fri 10:00–19:00 · Sat 10:00–16:00 · Sun closed</span></li><li><span class="card__ico">{ICON["doc"]}</span><span><b>GST</b>{GST}</span></li></ul></div>
{enquiry_form('Contact page')}</div></section>
<section class="section section--sand"><div class="wrap"><div class="head"><div><span class="eyebrow">What happens next</span><h2>After you <em>send it.</em></h2></div></div>
<div class="grid-4">{"".join(f'<div class="card rv"><span class="num">0{i + 1}</span><h3>{t}</h3><p>{d}</p></div>' for i, (t, d) in enumerate([("We read it", "A person, not an autoresponder. Within one business day."), ("We ask", "Usually a few questions. Crop, site and timeline drive everything."), ("We specify", "A written recommendation with the technical basis for each choice."), ("Then we quote", "Against the specification. In that order, not before it.")]))}</div></div></section>
<section class="section"><div class="wrap"><div class="head"><div><span class="eyebrow">Find us</span><h2>New Alipore, <em>Kolkata.</em></h2></div></div><iframe class="map" title="Map to GreenLeap, New Alipore, Kolkata" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={q.replace(' ', '+')}&output=embed"></iframe></div></section>'''
    page('contact.html', 'Contact GreenLeap | Polyhouse & Agri Supplies, Kolkata', 'Contact GreenLeap Enterprises, New Alipore, Kolkata. Call +91 98303 91947 or send your crop details for a written specification.', body, 'contact.html')


def legal(path, title, sections):
    body = f'<section class="section" style="padding-top:10rem"><div class="wrap legal"><span class="eyebrow">Legal</span><h1 style="font-size:clamp(2.4rem,5vw,3.8rem)">{title}</h1><p class="lede">Last updated: 9 December 2026</p>' + ''.join(f'<h2>{h}</h2>' + ''.join(f'<p>{x}</p>' for x in ps) for h, ps in sections) + '</div></section>'
    page(path, f'{title} | GreenLeap Enterprises', f'{title} for greenleapagro.com.', body, path, solid=True)


def legal_pages():
    legal('privacy.html', 'Privacy Policy', [
        ('What this covers', ['This policy explains how GreenLeap Enterprises (“we”) handles information collected through greenleapagro.com. It does not cover information collected offline.']),
        ('Information we collect', ['When you send an enquiry we collect the details you enter: typically your name, phone number, email address, location, and information about your crop and requirements. We need these to answer your enquiry.', 'This site does not set analytics or advertising cookies.']),
        ('How we use it', ['Enquiry details are used to respond to you and to prepare a specification and quotation. We do not sell or rent your details to anyone.']),
        ('WhatsApp', ['If you choose to contact us on WhatsApp, your message is handled under WhatsApp’s own terms and privacy policy.']),
        ('Retention', ['We keep enquiry records for as long as needed to serve the enquiry and any resulting order, and to meet our accounting and legal obligations. You can ask us to delete an enquiry that did not lead to an order at any time.']),
        ('Third parties', ['This site loads fonts from Google Fonts and an embedded Google Map on the contact page. These services may receive your IP address when the page loads, under Google’s own policies.']),
        ('Your rights', ['Under the Digital Personal Data Protection Act, 2023, you can ask to access, correct or erase the personal data you have given us. Call or WhatsApp us on ' + PHONE + ' to make a request.']),
        ('Contact', [f'GreenLeap Enterprises, {E(ADDRESS)}. Phone {PHONE}.'])])
    legal('terms.html', 'Terms of Use', [
        ('About these terms', ['These terms govern use of this website. They are not terms of sale: supply of goods is governed by the terms on our quotation and invoice.']),
        ('Information on this site', ['Product specifications, dimensions and technical figures are indicative and for general guidance. Nominal figures are subject to manufacturing tolerance, and specifications may change without notice.', 'Nothing on this site is a binding offer or a guarantee of performance in your conditions. Agronomic outcomes depend on factors outside our control, including site, climate, water, management and installation.']),
        ('Specification guidance', ['A written specification from us is a recommendation based on the information you supply. Please make sure that information is accurate and complete.']),
        ('Intellectual property', ['Text, photographs and video on this site belong to GreenLeap Enterprises unless stated otherwise, and may not be reused without permission.']),
        ('Liability', ['To the extent the law allows, we are not liable for loss arising from use of the general information on this website. This does not limit any rights you have under a contract of sale with us.']),
        ('Governing law', ['These terms are governed by the laws of India, and the courts at Kolkata, West Bengal have jurisdiction.']),
        ('Contact', [f'Questions can be directed to {PHONE} or through the contact page.'])])


def sitemap():
    urls = ['', 'about.html', 'products.html', 'quality.html', 'gallery.html', 'blog.html', 'contact.html', 'privacy.html', 'terms.html'] + [f'products/{s}.html' for s in ORDER]
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{SITE}/{u}</loc></url>' for u in urls) + '</urlset>\n')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
    (IMG / 'favicon.svg').write_text(LOGO.replace('currentColor', '#14301f').replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" '))


if __name__ == '__main__':
    home(); products_hub(); about(); quality(); gallery_page(); blog(); contact(); legal_pages(); sitemap()
    for p in PRODUCTS:
        product(p)
    print('built', len(list(OUT.rglob('*.html'))), 'pages')
