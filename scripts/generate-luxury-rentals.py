#!/usr/bin/env python3
"""Hub page: luxury flats for rent on Golf Course Road and Golf Course Extension Road (Rs 50,000+ a month).

14 Dec 2026, Arun ("50K", "Yes Built"): one page for searches like "luxury flat for rent golf course road gurgaon".
It lists every verified rental of Rs 50,000+ from assets/data/listings.js and links the premium society pages.
It borrows head, menu and footer from the Golf Course Extension Road location page, so the site shell stays one.
Run after generate-location-pages.js (the nightly website job does). Writes luxury-flats-for-rent-golf-course-road/index.html.
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://familyandflats.com'
SLUG = 'luxury-flats-for-rent-golf-course-road'
URL = f'{SITE}/{SLUG}/'
MIN_RENT = 50000
E = lambda s: html.escape(str(s or ''), quote=True)
TITLE = 'Luxury Flats for Rent on Golf Course Road & Extension, Gurgaon'
DESC = ('Verified luxury flats for rent from ₹50,000 a month on Golf Course Road and Golf Course Extension Road, '
        'Gurgaon: IREO Skyon, Mahindra Luminare, Emaar Palm Drive, DLF Princeton Estate and more.')
# the premium societies where rents of Rs 50,000+ are usual (slug, name, sector, road)
SOCIETIES = [
    ('ireo-skyon', 'IREO Skyon', '60', 'Golf Course Ext Road'),
    ('ireograndarch', 'IREO Grand Arch', '58', 'Golf Course Ext Road'),
    ('ireo-victory-valley', 'IREO Victory Valley', '67', 'Golf Course Ext Road'),
    ('mahindra-luminare', 'Mahindra Luminare', '59', 'Golf Course Ext Road'),
    ('conscienthineselevate', 'Conscient Hines Elevate', '59', 'Golf Course Ext Road'),
    ('emaar-mgf-the-palm-drive', 'Emaar Palm Drive & The Enclave', '66', 'Golf Course Ext Road'),
    ('emaar-mgf-marbella', 'Emaar Marbella', '66', 'Golf Course Ext Road'),
    ('m3m-golf-estate', 'M3M Golf Estate', '65', 'Golf Course Ext Road'),
    ('trump-towers', 'Trump Towers', '65', 'Golf Course Ext Road'),
    ('dlf-princeton-estate', 'DLF Princeton Estate', '53', 'Golf Course Road'),
]


def flats():
    js = ("const vm=require('vm');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(require('fs').readFileSync(0,'utf8'),c);process.stdout.write(JSON.stringify(c.window.FF_LISTINGS||[]))")
    src = open(os.path.join(ROOT, 'assets/data/listings.js'), encoding='utf-8-sig').read()
    out = subprocess.run(['node', '-e', js], input=src, capture_output=True, text=True, check=True).stdout
    keep = []
    for l in json.loads(out):
        if not str(l.get('status', '')).startswith('Verified') or l.get('type') != 'Lease' or not l.get('image'):
            continue
        m = re.search(r'([\d,]+)\s*/\s*month', str(l.get('price', '')))
        rent = int(m.group(1).replace(',', '')) if m else 0
        if rent >= MIN_RENT:
            keep.append((rent, l))
    return [l for _, l in sorted(keep, key=lambda x: -x[0])]


def card(l):
    bhk = re.sub(r'(\d)BHK', r'\1 BHK', str(l.get('bhk', '')))
    size = re.sub(r'\s*Sq\.?\s*Ft\.?', ' sq. ft.', str(l.get('size', '')), flags=re.I).strip()
    bits = ' · '.join(x for x in (size, l.get('furnishing')) if x)
    price = str(l.get('price', '')).replace('Rs. ', '₹')
    where = re.sub(r',\s*Gurugram$', '', str(l.get('location', '')))
    return (f'<a class="ffloc-flat" href="{E(l.get("detailUrl"))}"><img src="{E(l["image"])}" alt="{E(bhk)} flat for rent in {E(l.get("project"))}" '
            f'loading="lazy" width="320" height="220"><span class="ffloc-tag">For rent · verified</span><b>{E(bhk)} in {E(l.get("project"))}</b>'
            f'<span>{E(where)}</span><span>{E(bits)}</span><strong>{E(price)}</strong></a>')


def society(s):
    slug, name, sector, road = s
    if not os.path.exists(os.path.join(ROOT, 'projects', slug, 'index.html')):
        return ''
    return (f'<a class="ffloc-proj noimg" href="/projects/{slug}/"><span class="ffloc-ph" aria-hidden="true">{E("".join(w[0] for w in name.split()[:2]))}</span>'
            f'<span class="ffloc-pt"><b>{E(name)}</b><span>Sector {sector}, {road}</span><span class="ffloc-inv">Rent &amp; resale</span></span></a>')


def main():
    tpl_path = os.path.join(ROOT, 'locations/golf-course-extension-road-gurugram/index.html')
    tpl = open(tpl_path, encoding='utf-8-sig').read()
    fl = flats()
    faqs = [
        ('What rent range does Family&Flats handle?', 'Mostly ₹50,000 to ₹3 lakh a month: 2 to 5 BHK flats and penthouses in established societies on Golf Course Road and Golf Course Extension Road.'),
        ('Are these flats verified?', 'Yes. Every flat on this page has been checked by our team with the owner side, with real photos and video. We confirm the price and availability again before your visit.'),
        ('Can you find a flat that is not listed here?', 'Yes. Most good homes are rented before they are advertised. Tell us the society, BHK, furnishing and budget, and we check current homes with owners.'),
        ('Do you help with the agreement and move-in?', 'Yes. One advisor handles the shortlist, visits, negotiation, rent agreement, police verification and handover.'),
    ]
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': URL + '#webpage', 'url': URL, 'name': TITLE, 'description': DESC,
         'isPartOf': {'@type': 'WebSite', 'name': 'Family&Flats', 'url': SITE + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Luxury flats for rent', 'item': URL}]},
        {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': SITE + l['detailUrl'], 'name': l.get('title')} for i, l in enumerate(fl)]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]},
    ]}
    wa = 'https://wa.me/919319305800?text=' + 'Hi%20Family%26Flats%2C%20I%20am%20looking%20for%20a%20flat%20for%20rent%20on%20Golf%20Course%20Road%20%2F%20Extension%20Road.%20Budget%3A%20'
    main_html = f'''  <main class="ffloc">
    <nav class="ffloc-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>›</span>Luxury flats for rent</nav>
    <header class="ffloc-hero">
      <span class="ffloc-kicker"><i class="fa-solid fa-location-dot" aria-hidden="true"></i> Gurugram · Golf Course Road &amp; Extension Road</span>
      <h1>Luxury flats for rent on Golf Course Road &amp; Golf Course Extension Road</h1>
      <p class="ffloc-lede">Premium rentals from ₹50,000 a month in Gurgaon's established societies. Every flat here is verified by Family&amp;Flats, with real photos and video. One advisor handles the visits, negotiation, agreement and handover.</p>
      <div class="ffloc-facts">
        <div><b>{len(fl)}</b><span>verified rentals now</span></div>
        <div><b>₹50K+</b><span>a month</span></div>
        <div><b>{sum(1 for s in SOCIETIES if os.path.exists(os.path.join(ROOT, 'projects', s[0], 'index.html')))}</b><span>premium societies</span></div>
        <div><b>2012</b><span>working since</span></div>
      </div>
      <div class="ffloc-cta"><a class="ffloc-btn" href="{wa}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i> Share your requirement</a></div>
    </header>

    <section class="ffloc-sec" aria-labelledby="ffl-flats">
      <h2 id="ffl-flats">Verified luxury rentals available now</h2>
      <p class="ffloc-note">Asking rents; we confirm price and availability with the owner before your visit.</p>
      <div class="ffloc-flats">{"".join(card(l) for l in fl) or '<p>New verified flats are added every week. Tell us your budget and we check current homes with owners.</p>'}</div>
    </section>
    <section class="ffloc-sec" aria-labelledby="ffl-soc">
      <h2 id="ffl-soc">Premium societies we cover</h2>
      <p class="ffloc-note">Each page lists our verified flats and current homes for rent and sale in that society.</p>
      <div class="ffloc-projs">{"".join(society(s) for s in SOCIETIES)}</div>
      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="/lease.html">All homes for rent</a> <a class="ffloc-btn ghost" href="/locations/golf-course-extension-road-gurugram/">All projects on Golf Course Extension Road</a></p>
    </section>
    <section class="ffloc-sec ffloc-two" aria-labelledby="ffl-help">
      <div>
        <h2 id="ffl-help">Looking for something specific?</h2>
        <p>Tell us the society, BHK, furnishing and budget. We check homes with owners, including ones not yet advertised, and send photos and video before any visit.</p>
        <form data-ff-enquiry><input type="hidden" name="project" value="Luxury rental, Golf Course Road"><noscript><p>Call or WhatsApp +91 93193 05800 to share your requirement.</p></noscript></form>
      </div>
      <div>
        <h2>Common questions</h2>
        <dl class="ffloc-faq">{"".join(f"<dt>{E(q)}</dt><dd>{E(a)}</dd>" for q, a in faqs)}</dl>
      </div>
    </section>
  </main>'''

    out = tpl
    out = re.sub(r'<!-- Generated by scripts/generate-location-pages\.js[^>]*-->', '<!-- Generated by scripts/generate-luxury-rentals.py from assets/data/listings.js. Do not edit by hand. -->', out, count=1)
    out = re.sub(r'<title>.*?</title>', f'<title>{E(TITLE)}</title>', out, count=1, flags=re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(DESC)}">', out, count=1)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', out, count=1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(TITLE)}">', out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(DESC)}">', out, count=1)
    out = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{URL}">', out, count=1)
    if fl:
        out = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}{fl[0]["image"]}">', out, count=1)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', out, count=1, flags=re.S)
    out, n = re.subn(r'  <main class="ffloc">.*?  </main>', lambda m: main_html, out, count=1, flags=re.S)
    if n != 1:
        sys.exit('template changed: <main class="ffloc"> not found')
    os.makedirs(os.path.join(ROOT, SLUG), exist_ok=True)
    open(os.path.join(ROOT, SLUG, 'index.html'), 'w', encoding='utf-8', newline='\n').write(out)

    sm = os.path.join(ROOT, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    if URL not in s:
        s = s.replace('</urlset>', f'  <url><loc>{URL}</loc><changefreq>daily</changefreq><priority>0.8</priority></url>\n</urlset>', 1)
        open(sm, 'w', encoding='utf-8', newline='').write(s)
    print(f'LUXURY_RENTALS_DONE flats={len(fl)}')


if __name__ == '__main__':
    main()
