#!/usr/bin/env python3
"""Area and size pages: /flats/<rent|sale>/<road>/ and /flats/<rent|sale>/<road>/<n>-bhk/, plus the hub /flats/.

19 Dec 2026, Arun ("Yes build them"): people search "3 BHK rent Golf Course Extension Road", not one flat.
Flow: hub -> road page (rent or sale) -> size page -> project page -> flat page; every flat page links back up.
RULE for every future listing: prerender-flat-pages.js runs this script, so a new live flat is added to its road and
size page, and a page that does not exist yet is made. A page once made is never deleted (a rented or sold flat
leaves an empty page that still takes requirements), so Google keeps the address.
Never shows a flat number, tower, floor or series. Facts come only from assets/data/listings.js.
Writes flats/**/index.html, a "More like this" block on each flat page, and sitemap entries.
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://familyandflats.com'
E = lambda s: html.escape(str(s or ''), quote=True)
REVIEWS = 'https://www.google.com/maps?cid=4800625275091452179'
WA = '919319305800'

ROADS = {
    'golf-course-extension-road': ('Golf Course Extension Road',
        'Golf Course Extension Road continues Golf Course Road towards Sohna Road. Its gated societies in Sectors 58 to 69 '
        '(IREO, Emaar, M3M, Mahindra, SmartWorld and more) are known for larger flats, green open areas, clubhouses and '
        'quick access to Golf Course Road, Sohna Road and the Southern Peripheral Road.'),
    'golf-course-road': ('Golf Course Road',
        "Golf Course Road is Gurgaon's best-known address: DLF Phase 5 and Sectors 42 to 56, with the Rapid Metro along "
        'the road, top schools, hospitals and offices close by, and some of the oldest premium societies in the city.'),
    'southern-peripheral-road': ('Southern Peripheral Road',
        'The Southern Peripheral Road (SPR) links Golf Course Extension Road with NH-48. Societies along it, in Sectors '
        '67A to 76, offer newer buildings and good value close to the Extension Road.'),
}
GUIDE = {  # 21 Dec 2026 (Arun "make it"): fuller road pages, general facts only, no prices beyond our own flats
    'golf-course-extension-road': [
        ('Who it suits', 'Families who want a larger flat in a gated society with a clubhouse, pool and open green areas, and are fine driving 10 to 20 minutes to Golf Course Road or Cyber City.'),
        ('Sectors and societies', 'Sectors 58 to 69. Well-known societies include IREO Victory Valley, IREO Grand Arch, IREO Skyon, Emaar Palm Drive, M3M Golf Estate, Mahindra Luminare and Tulip Leaf.'),
        ('Getting around', 'Direct roads to Golf Course Road, Sohna Road and the Southern Peripheral Road, which connects to NH-48 and the Dwarka Expressway. There is no metro on the road itself yet.'),
        ('What to check before you rent or buy', 'Tower and floor facing, the maintenance charge per square foot, power backup, parking slots, and for older towers, the state of the lifts and seepage. We check these with the owner before your visit.'),
    ],
    'golf-course-road': [
        ('Who it suits', 'People who want the shortest drive to Cyber City and DLF offices, the Rapid Metro at the door, and established neighbourhoods with top schools and hospitals nearby.'),
        ('Sectors and societies', 'DLF Phase 5 and Sectors 42 to 56, with premium DLF and other societies, many of them among the oldest high-end addresses in Gurgaon.'),
        ('Getting around', 'Rapid Metro stations along the road, quick access to MG Road, Cyber City and NH-48.'),
        ('What to check before you rent or buy', 'Age of the tower and recent renovation, parking, power backup, and the society rules for pets and domestic help. We check these with the owner before your visit.'),
    ],
    'southern-peripheral-road': [
        ('Who it suits', 'Families looking for newer buildings and better value, close to Golf Course Extension Road.'),
        ('Sectors and societies', 'Sectors 67A to 76, mostly newer high-rise societies.'),
        ('Getting around', 'The road links Golf Course Extension Road with NH-48 and the Dwarka Expressway.'),
        ('What to check before you rent or buy', 'Completion and occupancy status of the tower, the developer\'s maintenance record and market access. We check these with the owner before your visit.'),
    ],
}

WORD = {'rent': ('Lease', 'Rent', 'rent'), 'sale': ('Sale', 'Sale', 'sale')}


def listings():
    js = ("const vm=require('vm');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(require('fs').readFileSync(0,'utf8'),c);process.stdout.write(JSON.stringify(c.window.FF_LISTINGS||[]))")
    src = open(os.path.join(ROOT, 'assets/data/listings.js'), encoding='utf-8-sig').read()
    out = subprocess.run(['node', '-e', js], input=src, capture_output=True, text=True, check=True).stdout
    seen, keep = set(), []
    for l in json.loads(out):
        if not l or l.get('id') in seen or not l.get('detailUrl') or not str(l.get('status', '')).startswith('Verified'):
            continue
        if not (l.get('image') or l.get('underConstruction')):
            continue
        seen.add(l.get('id'))
        keep.append(l)
    return keep


def road_of(l):
    loc = str(l.get('location', ''))
    for slug, (name, _) in ROADS.items():
        if re.search(r'\b' + re.escape(name) + r'\b', loc, re.I) and not (slug == 'golf-course-road' and re.search('extension', loc, re.I)):
            return slug
    return None


def bhk_of(l):
    m = re.search(r'(\d+)', str(l.get('bhk', '')))
    return int(m.group(1)) if m else None


def money(l):
    t = str(l.get('price', '')).replace(',', '')
    m = re.search(r'(\d+(?:\.\d+)?)', t)
    if not m:
        return 0
    v = float(m.group(1))
    return v * 1e7 if re.search('cr', t, re.I) else v * 1e5 if re.search('lakh|lac', t, re.I) else v


def kind_of(l):
    return 'rent' if l.get('type') == 'Lease' else 'sale'


def url(kind, road=None, n=None):
    return '/flats/' + (f'{kind}/' if kind else '') + (f'{road}/' if road else '') + (f'{n}-bhk/' if n else '')


def card(l):
    kind = kind_of(l)
    bhk = re.sub(r'(\d)\s*BHK', r'\1 BHK', str(l.get('bhk', '')))
    size = re.sub(r'\s*Sq\.?\s*Ft\.?', ' sq. ft.', str(l.get('size', '')), flags=re.I).strip()
    bits = ' · '.join(x for x in (size, l.get('furnishing')) if x)
    price = str(l.get('price', '')).replace('Rs. ', '₹')
    where = re.sub(r',\s*Gurugram$', '', str(l.get('location', '')))
    img = (f'<img src="{E(l["image"])}" alt="{E(bhk)} flat for {kind} in {E(l.get("project"))}" loading="lazy" width="320" height="220">'
           if l.get('image') else '')
    return (f'<a class="ffloc-flat" href="{E(l.get("detailUrl"))}">{img}<span class="ffloc-tag">{"Direct owner · under construction" if l.get("underConstruction") else f"For {kind} · verified"}</span>'
            f'<b>{E(bhk)} in {E(l.get("project"))}</b><span>{E(where)}</span><span>{E(bits)}</span><strong>{E(price)}</strong></a>')


def project_link(p):
    name, purl, sector = p
    ini = ''.join(w[0] for w in name.split()[:2])
    return (f'<a class="ffloc-proj noimg" href="{E(purl)}"><span class="ffloc-ph" aria-hidden="true">{E(ini)}</span>'
            f'<span class="ffloc-pt"><b>{E(name)}</b><span>{E(sector)}</span><span class="ffloc-inv">Project guide</span></span></a>')


def chips(items):
    return '<p class="ffa-chips">' + ''.join(
        f'<a class="ffa-chip{" on" if on else ""}" href="{E(h)}"{" aria-current=\"page\"" if on else ""}>{E(t)}</a>' for t, h, on in items) + '</p>'


STYLE = ('<style>.ffa-chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 0}.ffa-chip{display:inline-flex;align-items:center;'
         'min-height:40px;padding:0 16px;border:1px solid var(--b-line,#d9dee5);border-radius:999px;font-weight:700;color:var(--b-ink,#0b1b33);'
         'text-decoration:none;background:#fff}.ffa-chip.on{background:var(--b-green,#0f6b4f);border-color:var(--b-green,#0f6b4f);color:#fff}'
         '.ffa-rev{display:inline-flex;gap:6px;align-items:center;margin-top:12px;font-weight:700;color:var(--b-ink,#0b1b33)}'
         '.ffa-rev i{color:#f5a623}.ffa-intro{max-width:72ch}</style>')


def fit(*parts, limit=160):
    """Join whole sentences while they fit in `limit` characters (SEO fix 21 Dec: never cut mid-word)."""
    out = parts[0]
    for p in parts[1:]:
        if len(out) + 1 + len(p) <= limit:
            out += ' ' + p
    return out


def page(tpl, path_url, title, desc, crumbs, h1, kicker, lede, facts, sections, faqs, enquiry, og_img):
    full = SITE + path_url
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': full + '#webpage', 'url': full, 'name': title, 'description': desc,
         'isPartOf': {'@type': 'WebSite', 'name': 'Family&Flats', 'url': SITE + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + h} for i, (n, h) in enumerate(crumbs)]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]},
    ]}
    nav = ''.join(f'<a href="{E(h)}">{E(n)}</a><span>›</span>' for n, h in crumbs[:-1]) + E(crumbs[-1][0])
    fx = ''.join(f'<div{" style=\"grid-column:span 2\"" if b.startswith("₹") else ""}><b{" style=\"white-space:nowrap\"" if b.startswith("₹") else ""}>{E(b)}</b><span>{E(s)}</span></div>' for b, s in facts)
    wa = f'https://wa.me/{WA}?text=' + re.sub(' ', '%20', E(enquiry).replace('&amp;', '%26'))
    main_html = f'''  <main class="ffloc">
    {STYLE}
    <nav class="ffloc-crumbs" aria-label="Breadcrumb">{nav}</nav>
    <header class="ffloc-hero">
      <span class="ffloc-kicker"><i class="fa-solid fa-location-dot" aria-hidden="true"></i> {E(kicker)}</span>
      <h1>{E(h1)}</h1>
      <p class="ffloc-lede">{E(lede)}</p>
      <div class="ffloc-facts">{fx}</div>
      <a class="ffa-rev" href="{REVIEWS}" target="_blank" rel="noopener"><i class="fa-solid fa-star" aria-hidden="true"></i> Rated 5.0 on Google by 100+ clients</a>
      <div class="ffloc-cta"><a class="ffloc-btn" href="{wa}" target="_blank" rel="noopener"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i> Share your requirement</a></div>
    </header>
{sections}
    <section class="ffloc-sec ffloc-two" aria-labelledby="ffa-help">
      <div>
        <h2 id="ffa-help">Looking for something specific?</h2>
        <p>Tell us the society, BHK, furnishing and budget. We check homes with owners, including ones not yet advertised, and send photos and video before any visit.</p>
        <form data-ff-enquiry><input type="hidden" name="project" value="{E(h1)}"><noscript><p>Call or WhatsApp +91 93193 05800 to share your requirement.</p></noscript></form>
      </div>
      <div>
        <h2>Common questions</h2>
        <dl class="ffloc-faq">{"".join(f"<dt>{E(q)}</dt><dd>{E(a)}</dd>" for q, a in faqs)}</dl>
      </div>
    </section>
  </main>'''
    out = tpl
    out = re.sub(r'<!-- Generated by scripts/[^>]*-->', '<!-- Generated by scripts/generate-area-pages.py from assets/data/listings.js. Do not edit by hand. -->', out, count=1)
    out = re.sub(r'<title>.*?</title>', lambda m: f'<title>{E(title)}</title>', out, count=1, flags=re.S)
    for a, v in (('name="description"', desc), ('property="og:title"', title), ('property="og:description"', desc), ('property="og:url"', full)):
        out = re.sub(r'<meta ' + a + r' content="[^"]*">', lambda m: f'<meta {a} content="{E(v)}">', out, count=1)
    out = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{full}">', out, count=1)
    if og_img:
        out = re.sub(r'<meta property="og:image" content="[^"]*">', lambda m: f'<meta property="og:image" content="{SITE}{og_img}">', out, count=1)
    out = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>', out, count=1, flags=re.S)
    out, n = re.subn(r'  <main class="ffloc">.*?  </main>', lambda m: main_html, out, count=1, flags=re.S)
    if n != 1:
        sys.exit('template changed: <main class="ffloc"> not found')
    d = os.path.join(ROOT, path_url.strip('/'))
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, 'index.html')
    old = open(f, encoding='utf-8').read() if os.path.exists(f) else None
    if old != out:
        open(f, 'w', encoding='utf-8', newline='\n').write(out)
        return 1
    return 0


def price_range(fl, kind):
    vals = sorted(v for v in (money(l) for l in fl) if v)
    if not vals:
        return ('On request', 'price')
    fmt = (lambda v: f'{v / 1e5:.2f}'.rstrip('0').rstrip('.') + 'L' if v >= 1e5 else f'{round(v / 1e3)}k') if kind == 'rent' \
        else (lambda v: f'{v / 1e7:.2f}'.rstrip('0').rstrip('.') + ' Cr')
    lo, hi = fmt(vals[0]), fmt(vals[-1])
    if kind == 'sale' and lo != hi:
        lo = lo.replace(' Cr', '')
    return ('₹' + (lo if lo == hi else f'{lo}–{hi}'), 'a month' if kind == 'rent' else 'asking price')


# 24 Dec 2026 (Head of SEO): an under-construction resale is never called 'verified' or 'with real photos' (Arun 15 Dec 14:13).
UC_LINE = 'Ready flats are verified by Family&Flats with real photos; under-construction resales are direct from the owner.'


def faqs_for(kind, road_name, n=None, uc=False):
    what = f'{n} BHK flats' if n else 'flats'
    if kind == 'rent':
        return [
            (f'Are these {what} on {road_name} verified?', ('Ready flats are checked by our team with the owner side, with real photos. Under-construction resales come direct from the owner and are marked so. We confirm the price and availability again before your visit.' if uc
              else 'Yes. Every flat on this page has been checked by our team with the owner side, with real photos. We confirm the rent and availability again before your visit.')),
            ('Can you find a flat that is not listed here?', 'Yes. Many good homes are rented before they are advertised. Tell us the society, BHK, furnishing and budget, and we check current homes with owners.'),
            ('Do you help with the agreement and move-in?', 'Yes. One advisor handles the shortlist, visits, negotiation, rent agreement, police verification and handover.'),
        ]
    return [
        (f'Are these {what} on {road_name} verified?', ('Ready flats are checked by our team with the owner side, with real photos. Under-construction resales come direct from the owner and are marked so. We confirm the price and papers again before you decide.' if uc
          else 'Yes. Every flat on this page has been checked by our team with the owner side. We confirm the price and papers again before your visit.')),
        ('Can you find a flat that is not listed here?', 'Yes. Tell us the society, BHK and budget, and we check current homes with owners, including ones not yet advertised.'),
        ('Do you help with the papers and registry?', 'Yes. One advisor handles the shortlist, visits, negotiation, agreement to sell and the registry steps, with your lawyer or bank where needed.'),
    ]


def projects_of(fl):
    seen, out = set(), []
    for l in fl:
        p, u = l.get('project'), l.get('projectUrl')
        if p and u and p not in seen and os.path.exists(os.path.join(ROOT, u.strip('/'), 'index.html')):
            seen.add(p)
            sec = (re.search(r'Sector\s*\d+[A-Z]?', str(l.get('location', ''))) or [''])[0]
            out.append((p, u, sec))
    return out


def existing_pages():
    """(kind, road, n) for every area page already on the site: they stay, even with no flat today."""
    base = os.path.join(ROOT, 'flats')
    out = set()
    for kind in ('rent', 'sale'):
        for road in ROADS:
            d = os.path.join(base, kind, road)
            if os.path.isdir(d):
                out.add((kind, road, None))
                for sub in os.listdir(d):
                    m = re.fullmatch(r'(\d+)-bhk', sub)
                    if m and os.path.exists(os.path.join(d, sub, 'index.html')):
                        out.add((kind, road, int(m.group(1))))
    return out


def flat_links(fl_all):
    """A 'More like this' block on each flat page, right after <main>, between markers."""
    S, END = '<!-- ff-area-links:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-area-links:end -->'
    n_changed = 0
    for l in fl_all:
        road, n, kind = road_of(l), bhk_of(l), kind_of(l)
        f = os.path.join(ROOT, l['detailUrl'].lstrip('/') + ('' if l['detailUrl'].endswith('.html') else '.html'))
        if not road or not os.path.exists(f):
            continue
        rname = ROADS[road][0]
        links = []
        if l.get('twin'):  # the same flat is also listed for the other side (owner: rent or sale, whichever comes first)
            links.append((f'This flat is also for {"sale" if kind == "rent" else "rent"}', l['twin']))
        if n:
            links.append((f'More {n} BHK flats for {kind} on {rname}', url(kind, road, n)))
        links.append((f'All flats for {kind} on {rname}', url(kind, road)))
        if l.get('projectUrl'):
            links.append((f'{l.get("project")}: project guide', l['projectUrl']))
        block = (f'{S}<nav class="ffa-more" aria-label="More like this" style="max-width:1180px;margin:8px auto 32px;padding:0 max(16px,env(safe-area-inset-left,0px))">'
                 f'<h2 style="font:800 20px Manrope,Arial,sans-serif;margin:0 0 10px">More like this</h2><ul style="margin:0;padding-left:20px;line-height:1.9">'
                 + ''.join(f'<li><a href="{E(h)}" style="color:#0f7a4f;font-weight:700;text-decoration:underline">{E(t)}</a></li>' for t, h in links) + f'</ul></nav>{END}')
        raw = open(f, encoding='utf-8').read()
        if S in raw:
            nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END), lambda m: block, raw, count=1, flags=re.S)
        elif '</main>' in raw:
            nxt = raw.replace('</main>', '</main>\n  ' + block, 1)
        else:
            continue
        if nxt != raw:
            open(f, 'w', encoding='utf-8', newline='').write(nxt)
            n_changed += 1
    return n_changed


def bhk_txt(l):
    return re.sub(r'(\d)\s*BHK', r'\1 BHK', str(l.get('bhk', '')))


def size_txt(l):
    return re.sub(r'\s*Sq\.?\s*Ft\.?', ' sq ft', str(l.get('size', '')), flags=re.I).strip()


def nice_price(l):
    t = str(l.get('price', '')).replace('Rs. ', '₹')
    return t if money(l) else 'price on request'




def price_answers(live):
    """24 Dec 2026 (Arun: "uptown should show like Victory Valley"): 'Flats by size' and 'quick answers' for a society
    in the ready-to-move category without a live flat of ours (the whole category, Arun 24 Dec 11:02). Every figure is read from that table on the page."""
    done = 0
    allp = json.load(open(os.path.join(ROOT, 'scripts/project-pages.json'), encoding='utf-8'))['projects']
    for slug in sorted({k for k, v in allp.items() if v.get('stage') in ('ready', 'under-construction', 'new-launch') and v.get('fullFaq')} - set(live)):
        f = os.path.join(ROOT, 'projects', slug, 'index.html')
        old = open(f, encoding='utf-8', newline='').read()
        t = old.replace('\r\n', '\n')
        P = allp[slug]
        uc = P['stage'] != 'ready'
        m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', t, re.S)
        sec = m.group(0) if m else ''
        strip = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x)).replace('/month', '').strip()
        tab = lambda h: [[strip(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr>(<td.*?)</tr>', (re.search(h + r'</h3>.*?</table>', sec, re.S) or [''])[0], re.S)]
        rent, sale = tab('Monthly rent'), tab('Asking price to buy')
        when = (re.search(r'read between (.+?)\. ', sec) or ['', ''])[1] if m else ''
        name, rd = P['name'], P.get('road') or 'Golf Course Extension Road'
        slugify = lambda r: re.sub(r'[^a-z]+', '-', r.lower()).strip('-')
        lrd = rd if os.path.isdir(os.path.join(ROOT, 'flats/rent', slugify(rd))) or os.path.isdir(os.path.join(ROOT, 'flats/sale', slugify(rd))) else 'Golf Course Extension Road'   # only link area pages that exist
        key = slugify(lrd)
        dt = '<dt style="font-weight:800;margin-top:14px">%s</dt><dd style="margin:4px 0 0">%s</dd>'
        join = lambda rows, u: '; '.join(f'{r[0]} about {r[1]}{u} (most ads {r[2]})' for r in rows)
        chips = ''.join(f'<a class="ffbl" href="#prices">{r[0]} rent {r[1]}</a>' for r in rent) + ''.join(f'<a class="ffbl" href="#prices">{r[0]} price {r[1]}</a>' for r in sale)
        chips = chips or ''.join(f'<a class="ffbl" href="#enquire">{E(b)}</a>' for b in P['bhk'])
        S1, E1 = '<!-- ff-bhk-links:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-bhk-links:end -->'
        S2, E2 = '<!-- ff-quick-answers:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-quick-answers:end -->'
        size = (f'{S1}<nav aria-label="Flats by size" style="max-width:1180px;margin:0 auto 8px;padding:0 max(16px,env(safe-area-inset-left,0px))"><style>.ffbl{{display:inline-flex;align-items:center;min-height:40px;padding:0 16px;margin:6px 8px 0 0;border:1px solid #d9dee5;border-radius:999px;font-weight:700;color:#0b1b33;text-decoration:none;background:#fff}}</style>'
                f'<h2 style="font-size:20px;margin:0 0 4px">Flats by size</h2>{chips}</nav>{E1}\n  ')
        qa = (f'{S2}<section class="section" id="quick-answers" aria-labelledby="qa-title"><div class="container" style="max-width:1180px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px))"><style>#quick-answers dd a{{color:#0f7a4f;font-weight:700;text-decoration:underline}}</style>'
              f'<h2 id="qa-title">{E(name)}: quick answers</h2><dl class="ffqa">'
              + (dt % (f'What is the rent in {E(name)}?', E(f'{join(rent, " a month")}. These are asking rents from broker ads read between {when}.')) if rent else '')
              + (dt % (f'What is the price of a {P.get("home", "flat")} in {E(name)}?', E(f'{join(sale, "")}. These are asking prices; final figures depend on floor, view and negotiation.')) if sale else '')
              + (dt % (f'What are the flat sizes in {E(name)}?', E(P['sizesText'])) if P.get('sizesText') else '')
              + (dt % (f'When is possession of {E(P["name"])}?', E(f'Expected possession: {P["possession"]}. Dates can move, so we share the latest before you book.')) if uc else '')
              + ('' if rent or sale else dt % (f'What is the price of a {P.get("home", "flat")} in {E(name)}?', 'We do not have enough recent ads to publish a fair figure here. <a href="#enquire">Tell us the size you want</a> and we check the current price with the developer or an owner reselling a booking.') if uc else dt % (f'What are the rent and price in {E(name)}?', 'We do not have enough recent ads to publish a fair figure here. <a href="#enquire">Tell us the size you want</a> and we check current asking figures with owners.'))
              + dt % (f'Which flats does Family&amp;Flats have in {E(name)} right now?', f'None is listed on our website today. <a href="#enquire">Tell us your size and budget</a> and we check current homes with ' + ('the developer and with owners reselling a booking.' if uc else 'owners.'))
              + dt % (f'Where is {E(name)}?', E(f'{name} is in Sector {P["sector"]}, {rd}, Gurugram (Gurgaon).'))
              + dt % (f'Where can I see similar flats near {E(name)}?', f'See our verified <a href="/flats/rent/{key}/">flats for rent on {E(lrd)}</a> and <a href="/flats/sale/{key}/">flats for sale on {E(lrd)}</a>.')
              + dt % (f'Who can help me {"buy" if uc else "rent or buy"} a flat in {E(name)}?', 'Family&amp;Flats, a Gurgaon real estate advisory working since 2012 and rated 5.0 on Google by 100+ clients. One advisor handles the shortlist, visits, negotiation and papers. Call or WhatsApp +91 93193 05800.')
              + f'</dl></div></section>{E2}\n')
        t = re.sub(re.escape(S1) + r'.*?' + re.escape(E1) + r'\n? *', '', t, flags=re.S)
        t = re.sub(re.escape(S2) + r'.*?' + re.escape(E2) + r'\n?', '', t, flags=re.S)
        a = '<section class="section white vvx-faq" id="faq">'
        assert t.count(a) == 1
        t = t.replace(a, size + qa + a, 1)
        t = t.replace('\n', '\r\n') if '\r\n' in old else t
        if t != old:
            open(f, 'w', encoding='utf-8', newline='').write(t); done += 1
    return done


def quick_answers(fl_all, keys):
    """'Quick answers' on each project page that has a live flat, written as plain facts that search engines and AI
    assistants can quote (Arun 19 Dec 2026, "how to rank on ChatGPT"). Rebuilt on every run, so prices stay current."""
    import datetime
    month = datetime.date.today().strftime('%B %Y')
    S, END = '<!-- ff-quick-answers:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-quick-answers:end -->'
    by_proj = {}
    for l in fl_all:
        if l.get('projectUrl'):
            by_proj.setdefault(l['projectUrl'], []).append(l)
    n_changed = 0
    for purl, fl in by_proj.items():
        f = os.path.join(ROOT, purl.strip('/'), 'index.html')
        if not os.path.exists(f):
            continue
        raw = open(f, encoding='utf-8').read()
        anchor = '<section class="section white vvx-faq" id="faq">'
        if S not in raw and anchor not in raw:
            continue
        name = ' and '.join(dict.fromkeys(l.get('project') for l in fl))
        where = re.sub(r',\s*Gurugram$', ', Gurugram (Gurgaon)', str(fl[0].get('location', '')))
        qa = []
        items = ''.join(
            f'<li><a href="{E(l["detailUrl"])}">{E(bhk_txt(l))} for {kind_of(l)}</a>: {E(nice_price(l))}'
            + (f', {E(l.get("furnishing"))}' if l.get('furnishing') else '')
            + (f', about {E(size_txt(l))}' if l.get('size') else '') + '</li>'
            for l in fl)
        qa.append((f'Which flats does Family&Flats have in {name} right now?', f'<ul style="margin:6px 0 0;padding-left:20px">{items}</ul><p>Checked {month}. ' + ('Under construction, direct from the owner.' if all(l.get('underConstruction') for l in fl) else UC_LINE.replace('&', '&amp;') if any(l.get('underConstruction') for l in fl) else 'Every flat is verified with the owner side, with real photos.') + '</p>'))
        for l in fl:
            n = bhk_of(l)
            if not n or not money(l):
                continue
            k = kind_of(l)
            pn = l.get('project')
            q = f'What is the {"rent" if k == "rent" else "price"} of a {n} BHK in {pn}?'
            a = (f'Our {"owner-direct" if l.get("underConstruction") else "verified"} {n} BHK {"for rent" if k == "rent" else "for sale"} in {pn} is listed at {nice_price(l)} ({month}). '
                 + ('Rents depend on floor, furnishing and view; ' if k == 'rent' else 'Prices depend on floor, size and view; ')
                 + 'we confirm the latest figure with the owner before your visit.')
            if q not in [x[0] for x in qa]:
                qa.append((q, E(a)))
        two = ' and ' in name
        qa.append((f'Where {"are" if two else "is"} {name}?', E(f'{name} {"are" if two else "is"} in {where}.')))
        r = road_of(fl[0])
        if r:
            links = ' and '.join(f'<a href="{url(k, r)}">flats for {WORD[k][2]} on {E(ROADS[r][0])}</a>' for k in ('rent', 'sale') if (k, r, None) in keys)
            if links:
                qa.append((f'Where can I see similar flats near {name}?', f'See our verified {links}.'))
        qa.append((f'Who can help me rent or buy a flat in {name}?', E('Family&Flats, a Gurgaon real estate advisory working since 2012 and rated 5.0 on Google by 100+ clients. '
                   'One advisor handles the shortlist, visits, negotiation and papers. Call or WhatsApp +91 93193 05800.')))
        block = (f'{S}<section class="section" id="quick-answers" aria-labelledby="qa-title"><div class="container" style="max-width:1180px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px))">'
                 '<style>#quick-answers dd a{color:#0f7a4f;font-weight:700;text-decoration:underline}</style>'
                 + f'<h2 id="qa-title">{E(name)}: quick answers</h2><dl class="ffqa">'
                 + ''.join(f'<dt style="font-weight:800;margin-top:14px">{E(q)}</dt><dd style="margin:4px 0 0">{a}</dd>' for q, a in qa)
                 + f'</dl></div></section>{END}\n')
        nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END) + r'\n?', lambda m: block, raw, count=1, flags=re.S) if S in raw else raw.replace(anchor, block + anchor, 1)
        if nxt != raw:
            open(f, 'w', encoding='utf-8', newline='').write(nxt)
            n_changed += 1
    return n_changed


def llms_txt(fl_all, keys):
    """The generated part of /llms.txt (the plain-text guide for AI assistants): live flats and area pages."""
    S, END = '<!-- generated:start -->', '<!-- generated:end -->'
    f = os.path.join(ROOT, 'llms.txt')
    raw = open(f, encoding='utf-8').read()
    lines = ['## Area pages (verified flats by road and size)']
    for kind, road, n in sorted(keys, key=lambda k: (k[0], list(ROADS).index(k[1]), k[2] or 0)):
        lines.append(f'- {(str(n) + " BHK f") if n else "F"}lats for {WORD[kind][2]} on {ROADS[road][0]}: {SITE}{url(kind, road, n)}')
    lines += ['', '## Flats available now (verified unless marked under construction)']
    for l in sorted(fl_all, key=lambda l: (kind_of(l), l.get('project', ''))):
        bhk = re.sub(r'(\d)\s*BHK', r'\1 BHK', str(l.get('bhk', '')))
        loc = re.sub(r',\s*Gurugram$', '', str(l.get('location', '')))
        lines.append(f'- {bhk} for {kind_of(l)} in {l.get("project")}, {loc}: {nice_price(l)}{" (under construction, direct from the owner)" if l.get("underConstruction") else ""}. {SITE}{l["detailUrl"]}')
    lines += ['', '## Project guides']
    seen = set()
    for l in fl_all:
        u = l.get('projectUrl')
        if u and u not in seen and os.path.exists(os.path.join(ROOT, u.strip('/'), 'index.html')):
            seen.add(u)
            names = ' and '.join(dict.fromkeys(x.get('project') for x in fl_all if x.get('projectUrl') == u))
            lines.append(f'- {names}: {SITE}{u}')
    eps = sorted(d for d in os.listdir(os.path.join(ROOT, 'series', 'mandates')) if os.path.exists(os.path.join(ROOT, 'series', 'mandates', d, 'index.html'))) if os.path.isdir(os.path.join(ROOT, 'series', 'mandates')) else []
    if eps:
        lines += ['', '## Infotainment series: Mandates (selling a flat, Hinglish, full transcripts)', f'- All episodes: {SITE}/series/mandates/']
        lines += [f'- Episode page: {SITE}/series/mandates/{d}/' for d in eps]
    fsd = os.path.join(ROOT, 'series', 'festive-specials')   # 24 Dec 2026: festival stories, own category
    sps = sorted(d for d in os.listdir(fsd) if os.path.exists(os.path.join(fsd, d, 'index.html'))) if os.path.isdir(fsd) else []
    if sps:
        lines += ['', '## Festive Specials (short festival stories, Hinglish, full transcripts)', f'- All specials: {SITE}/series/festive-specials/']
        lines += [f'- Story page: {SITE}/series/festive-specials/{d}/' for d in sps]
    block = S + '\n' + '\n'.join(lines) + '\n' + END
    nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END), lambda m: block, raw, count=1, flags=re.S) if S in raw else raw.rstrip('\n') + '\n\n' + block + '\n'
    if nxt != raw:
        open(f, 'w', encoding='utf-8', newline='\n').write(nxt)
        return 1
    return 0


def home_links(keys, groups):
    """'Browse by size' row on the home page inside the Browse by location section (Arun 19 Dec 2026)."""
    S, END = '<!-- ff-area-home:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-area-home:end -->'
    f = os.path.join(ROOT, 'index.html')
    raw = open(f, encoding='utf-8').read()
    items = []
    for kind, road, n in sorted((k for k in keys if k[2]), key=lambda k: (k[0], list(ROADS).index(k[1]), k[2])):
        cnt = len(groups.get((kind, road, n), []))
        items.append(f'<a href="{url(kind, road, n)}"><b>{n} BHK for {WORD[kind][2]}</b><span>{E(ROADS[road][0])} · {cnt} now</span></a>')
    block = (f'{S}<div class="hb-head" style="margin-top:28px"><div><p class="hb-eyebrow">Browse by size</p><h3 style="margin:0">Flats by road and BHK</h3></div>'
             f'<a class="hb-link" href="/flats/">All areas</a></div><div class="hb-lgrid">{"".join(items)}</div>{END}')
    anchor = '<a href="/locations/golf-course-extension-road-gurugram/#sector-67"><b>Sector 67</b><span>IREO Victory Valley</span></a>\n      </div>'
    if S in raw:
        nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END), lambda m: block, raw, count=1, flags=re.S)
    elif anchor in raw:
        nxt = raw.replace(anchor, anchor + '\n      ' + block, 1)
    else:
        return 0
    if nxt != raw:
        open(f, 'w', encoding='utf-8', newline='').write(nxt)
        return 1
    return 0


def vv_report(tpl):
    """IREO Victory Valley rents and prices from the broker ads we read every day (Arun 19 Dec 2026: rank on Google and
    ChatGPT with data nobody else publishes). Typical figure (median) and middle range per home, by quarter.
    No broker names, flat numbers, towers or floors. Rebuilt on every run from assets/data/agent-ads.js."""
    import datetime
    import statistics
    src = os.path.join(ROOT, 'assets/data/agent-ads.js')
    if not os.path.exists(src):
        return 0
    js = ("const vm=require('vm');const c={window:{}};vm.createContext(c);"
          "vm.runInContext(require('fs').readFileSync(0,'utf8'),c);process.stdout.write(JSON.stringify(c.window.FF_AGENT_ADS||[]))")
    ads = json.loads(subprocess.run(['node', '-e', js], input=open(src, encoding='utf-8-sig').read(), capture_output=True, text=True, check=True).stdout)
    ads = [a for a in ads if a.get('projectSlug') == 'ireovictoryvalley' and a.get('price') and a.get('bhk') and a.get('advertisedOn')]
    if len(ads) < 30:
        return 0

    def qk(d):
        return (int(d[:4]), (int(d[5:7]) - 1) // 3 + 1)

    def qname(k):
        return ['Jan–Mar', 'Apr–Jun', 'Jul–Sep', 'Oct–Dec'][k[1] - 1] + f' {k[0]}'

    def fm(v, kind):
        if kind == 'Lease':
            return f'₹{v / 1e5:.2f}'.rstrip('0').rstrip('.') + ' L' if v >= 1e5 else f'₹{round(v / 1e3)}k'
        return f'₹{v / 1e7:.2f}'.rstrip('0').rstrip('.') + ' Cr'

    def mid(vals):
        v = sorted(vals)
        return statistics.median(v), v[int(len(v) * 0.2)], v[min(len(v) - 1, int(len(v) * 0.8))]

    def dt(d):
        x = datetime.date.fromisoformat(d)
        return f'{x.day} {x.strftime("%B %Y")}'

    latest, first = max(a['advertisedOn'] for a in ads), min(a['advertisedOn'] for a in ads)
    rows, stats = {'Lease': [], 'Sale': []}, []
    for kind in ('Lease', 'Sale'):
        for n in sorted({a['bhk'] for a in ads if a['type'] == kind}):
            g = [a for a in ads if a['type'] == kind and a['bhk'] == n]
            if len(g) < 3:
                continue
            med, lo, hi = mid([a['price'] for a in g])
            psf = [a['price'] / a['size'] for a in g if a.get('size')]
            label = f'{n} BHK' if n < 6 else 'Penthouse'
            cells = [label, f'<b>{fm(med, kind)}</b>' + ('/month' if kind == 'Lease' else ''), f'{fm(lo, kind)}–{fm(hi, kind)}']
            if kind == 'Sale':
                cells.append(f'₹{round(statistics.median(psf)):,}' if psf else '–')
            cells.append(str(len(g)))
            rows[kind].append('<tr>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>')
            stats.append((kind, label, med, lo, hi, len(g)))
    quarters = sorted({qk(a['advertisedOn']) for a in ads})
    trend = ''
    for kind in ('Lease', 'Sale'):
        common = sorted({a['bhk'] for a in ads if a['type'] == kind}, key=lambda n: -sum(1 for a in ads if a['type'] == kind and a['bhk'] == n))[:2]
        for n in sorted(common):
            cells = []
            for k in quarters:
                g = [a['price'] for a in ads if a['type'] == kind and a['bhk'] == n and qk(a['advertisedOn']) == k]
                cells.append(f'<td>{fm(statistics.median(g), kind) if len(g) >= 3 else "–"}<br><small>{len(g)} ads</small></td>')
            trend += f'<tr><td>{n} BHK {"rent" if kind == "Lease" else "sale"}</td>{"".join(cells)}</tr>'
    qhead = ''.join(f'<th>{qname(k)}</th>' for k in quarters)
    tbl = 'style="width:100%;border-collapse:collapse;min-width:480px"'
    css = ('<style>.ffr table td,.ffr table th{border-bottom:1px solid var(--b-line,#e3e7ec);padding:10px 8px;text-align:left;vertical-align:top}'
           '.ffr table th{font-size:13px;color:var(--b-mut,#5b6676)}.ffr .scroll{overflow-x:auto;margin-top:12px}.ffr small{color:var(--b-mut,#5b6676)}</style>')
    n_rent = sum(x[5] for x in stats if x[0] == 'Lease')
    n_sale = sum(x[5] for x in stats if x[0] == 'Sale')
    ours = [l for l in listings() if l.get('projectSlug') == 'ireovictoryvalley']
    our_links = ''.join(f'<a class="ffloc-btn ghost" href="{E(l["detailUrl"])}">Our verified {E(bhk_txt(l))} for {kind_of(l)}</a> ' for l in ours)
    sections = (
        f'    <section class="ffloc-sec ffr" aria-labelledby="ffr-rent">{css}\n'
        f'      <h2 id="ffr-rent">Monthly rent in IREO Victory Valley</h2>\n'
        f'      <p class="ffloc-note">Typical asking rent (median) and the middle range of {n_rent} rental ads, {dt(first)} to {dt(latest)}.</p>\n'
        f'      <div class="scroll"><table {tbl}><thead><tr><th>Home</th><th>Typical rent</th><th>Middle range</th><th>Ads</th></tr></thead><tbody>{"".join(rows["Lease"])}</tbody></table></div>\n'
        f'    </section>\n'
        f'    <section class="ffloc-sec ffr" aria-labelledby="ffr-sale">\n'
        f'      <h2 id="ffr-sale">Asking prices for sale in IREO Victory Valley</h2>\n'
        f'      <p class="ffloc-note">Typical asking price (median), middle range and price per sq. ft. of {n_sale} sale ads.</p>\n'
        f'      <div class="scroll"><table {tbl}><thead><tr><th>Home</th><th>Typical price</th><th>Middle range</th><th>Per sq. ft.</th><th>Ads</th></tr></thead><tbody>{"".join(rows["Sale"])}</tbody></table></div>\n'
        f'    </section>\n'
        f'    <section class="ffloc-sec ffr" aria-labelledby="ffr-trend">\n'
        f'      <h2 id="ffr-trend">How asking rents and prices moved</h2>\n'
        f'      <p class="ffloc-note">Typical asking figure by quarter for the most advertised homes. "–" means fewer than 3 ads that quarter.</p>\n'
        f'      <div class="scroll"><table {tbl}><thead><tr><th>Home</th>{qhead}</tr></thead><tbody>{trend}</tbody></table></div>\n'
        f'    </section>\n'
        f'    <section class="ffloc-sec" aria-labelledby="ffr-how">\n'
        f'      <h2 id="ffr-how">How we work these out</h2>\n'
        f'      <p>Family&amp;Flats reads the flats that brokers advertise for IREO Victory Valley every day. The same flat sent by several brokers counts once. '
        f'These are <b>asking</b> figures, not final deal prices: the final rent or price depends on floor, view, furnishing and negotiation. '
        f'Middle range = the middle 60% of ads. No flat number, tower, floor or broker is shown.</p>\n'
        f'      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="/projects/ireo-victory-valley/">IREO Victory Valley guide</a> {our_links}</p>\n'
        f'    </section>\n')
    rent3 = next((x for x in stats if x[0] == 'Lease' and x[1] == '3 BHK'), None)
    sale3 = next((x for x in stats if x[0] == 'Sale' and x[1] == '3 BHK'), None)
    lede = (f'What flats in IREO Victory Valley, Sector 67, Golf Course Extension Road, are asking, from {len(ads)} broker ads that Family&Flats '
            f'read between {dt(first)} and {dt(latest)}.'
            + (f' A 3 BHK typically asks {fm(rent3[2], "Lease")} a month to rent' if rent3 else '')
            + (f' and {fm(sale3[2], "Sale")} to buy.' if sale3 else '.'))
    short = datetime.date.fromisoformat(latest)
    facts = [(str(len(ads)), 'broker ads read'), (f'{short.day} {short.strftime("%b %Y")}', 'latest ad')]
    faqs = []
    for kind, label, med, lo, hi, cnt in stats:
        word = 'rent' if kind == 'Lease' else 'price'
        per = ' a month' if kind == 'Lease' else ''
        faqs.append((f'What is the {word} of a {label} in IREO Victory Valley?',
                     f'Typically about {fm(med, kind)}{per}; most ads ask {fm(lo, kind)} to {fm(hi, kind)} ({cnt} ads, latest {dt(latest)}).'))
    faqs.append(('Are these final deal prices?', 'No. They are asking rents and prices from broker ads. Final figures depend on floor, view, furnishing and negotiation; we confirm with the owner before any visit.'))
    path = '/reports/ireo-victory-valley-rent-and-price/'
    month = dt(latest).split(' ', 1)[1]
    title = f'IREO Victory Valley Rent & Resale Prices, {month}'
    desc = fit(f'Asking rents and prices in IREO Victory Valley, Sector 67 Gurgaon, from {len(ads)} broker ads to {dt(latest)}.',
               'Typical figure and range for each BHK.', 'Trend by quarter.')
    crumbs = [('Home', '/'), ('IREO Victory Valley', '/projects/ireo-victory-valley/'), ('Rent & price report', path)]
    return page(tpl, path, title, desc, crumbs, 'IREO Victory Valley rent and price report', 'Gurugram · Sector 67 · Golf Course Extension Road',
                lede, facts, sections, faqs, 'Hi Family&Flats, I saw the Victory Valley rent and price report. I am looking for ', None)


BHK_MANIFEST = os.path.join(ROOT, 'assets/data/bhk-pages.json')  # every society BHK page ever made (for 301s)
HT_S, HT_E = '# ff-bhk-redirects:start (generated by scripts/generate-area-pages.py)', '# ff-bhk-redirects:end'


def bhk_slug(l, kind):
    pent = re.search('penthouse', ' '.join([str(l.get('bhk', '')), str(l.get('title', '')), ' '.join(l.get('tags') or [])]), re.I)
    n = bhk_of(l)
    return ('penthouse' if pent else f'{n}-bhk' if n else None), ('Penthouse' if pent else f'{n} BHK')


def society_prices(purl, label, kind):
    """The row for this BHK from the society page's #prices section (scripts/society-price-section.py), if any."""
    f = os.path.join(ROOT, purl.strip('/'), 'index.html')
    if not os.path.exists(f):
        return None
    raw = open(f, encoding='utf-8').read()
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', raw, re.S)
    if not m:
        return None
    block = m.group(0)
    part = block.split('<h3>Asking price to buy</h3>')
    part = part[0] if kind == 'rent' else (part[1] if len(part) > 1 else '')
    row = re.search(r'<tr><td>' + re.escape(label) + r'</td>(.*?)</tr>', part, re.S)
    if not row:
        return None
    cells = [html.unescape(re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', row.group(1), re.S)]
    ads = re.search(r'from (\d+) broker ads that Family&amp;Flats read between ([^.]+)\.', block)
    return cells, (ads.group(1), ads.group(2)) if ads else None


def society_bhk_pages(tpl, fl_all):
    """Society BHK pages, automatic (Arun 22 Dec 2026 07:49 'yes, BHK rule', 07:59 '1 verified', 08:06 'build them now').
    /projects/<society>/<n>-bhk-for-<rent|sale>/ exists while at least ONE live verified flat of that BHK and type is in
    that society. When the last one is rented or sold, the page is deleted and a 301 to the society page is written into
    .htaccess, and it leaves the sitemap. It never shows '0 flats'. Returns (live urls, removed urls)."""
    groups = {}
    for l in fl_all:
        purl, kind = l.get('projectUrl'), kind_of(l)
        slug, label = bhk_slug(l, kind)
        if not purl or not slug or not os.path.exists(os.path.join(ROOT, purl.strip('/'), 'index.html')):
            continue
        groups.setdefault((purl, f'{slug}-for-{kind}', label, kind), []).append(l)
    live, written = [], 0
    for (purl, sub, label, kind), fl in sorted(groups.items()):
        path = purl + sub + '/'
        names = list(dict.fromkeys(l.get('project') for l in fl))
        name = ' and '.join(names)
        word = 'rent' if kind == 'rent' else 'sale'
        where = re.sub(r',\s*Gurugram$', '', str(fl[0].get('location', '')))
        sector = (re.search(r'Sector\s*\d+[A-Z]?', where) or [''])[0]
        rng = price_range(fl, kind)
        sizes = sorted({size_txt(l) for l in fl if l.get('size')})
        sp = society_prices(purl, label, kind)
        # 23 Dec 2026 (Head of SEO, approved): under-construction resales never say 'verified' or 'real photos' (Arun 15 Dec).
        uc = any(l.get('underConstruction') for l in fl)
        facts = [(str(len(fl)), f'{"owner" if uc else "verified"} flat{"s" if len(fl) > 1 else ""} now'), (rng[0], 'our flat' + ('s' if len(fl) > 1 else '') + (' · a month' if kind == 'rent' else ''))]
        if sizes:
            facts.append((sizes[0] if len(sizes) == 1 else f'{sizes[0]}–{sizes[-1]}', 'size'))
        cards = ''.join(card(l) for l in sorted(fl, key=money))
        sections = (f'    <section class="ffloc-sec" aria-labelledby="ffb-now">\n      <h2 id="ffb-now">{E(label)} for {word} in {E(name)} now</h2>\n'
                    f'      <p class="ffloc-note">{"Under construction, direct from the owner. We confirm the price and availability with the owner for you." if uc else "Checked by our team with the owner side, with real photos. We confirm the " + ("rent" if kind == "rent" else "price") + " and availability again before your visit."}</p>\n'
                    f'      <div class="ffloc-flats">{cards}</div>\n    </section>\n')
        if sp:
            cells, ads = sp
            typical, most = cells[0], cells[1]
            per = (f' (about {cells[2]} per sq ft)' if kind == 'sale' and len(cells) > 2 and cells[2] != '–' else '')
            when = f' from {ads[0]} broker ads read between {ads[1]}' if ads else ''
            sections += (f'    <section class="ffloc-sec" aria-labelledby="ffb-mkt">\n      <h2 id="ffb-mkt">What a {E(label)} {"rents" if kind == "rent" else "sells"} for in {E(name)}</h2>\n'
                         f'      <p style="line-height:1.6;max-width:760px">Across the society, a {E(label)} typically asks <b>{E(typical)}</b>{per}; most ads ask {E(most)}{E(when)}. '
                         f'These are asking figures, not final deal prices: floor, view, furnishing and negotiation decide the final number. '
                         f'<a href="{E(purl)}#prices" style="color:#0f7a4f;font-weight:700;text-decoration:underline">All rents and prices in {E(name)}</a></p>\n    </section>\n')
        sections += (f'    <section class="ffloc-sec" aria-labelledby="ffb-more">\n      <h2 id="ffb-more">More in {E(name)}</h2>\n'
                     f'      <p class="ffloc-browse"><a class="ffloc-btn ghost" href="{E(purl)}">{E(name)}: society guide</a>'
                     + (f' <a class="ffloc-btn ghost" href="{url(kind, road_of(fl[0]))}">All flats for {word} on {E(ROADS[road_of(fl[0])][0])}</a>' if road_of(fl[0]) else '')
                     + '</p>\n    </section>\n')
        n_txt = 'One verified' if len(fl) == 1 else f'{len(fl)} verified'
        n_lede = ('One' if len(fl) == 1 else str(len(fl))) if uc else n_txt
        p_lede = f': {rng[0]}{" a month" if kind == "rent" else ""}.' if any(money(l) for l in fl) else ', price on request.'
        lede = (f'{n_lede} {label} flat{"s" if len(fl) > 1 else ""} for {word} in {name}, {where}{p_lede} '
                + ('Under construction, direct from the owner; one advisor from shortlist to papers.' if uc
                   else 'Photos and video on WhatsApp before you visit; one advisor from shortlist to papers.'))
        title = f'{label} Flats for {"Rent" if kind == "rent" else "Sale"} in {names[0]}, {sector or "Gurgaon"}' + (f' | {rng[0]}' if money(fl[0]) and len(fl) == 1 else '')
        # 22 Dec 2026 (Head of SEO): no ': On request.' and no 'verified / real photos' for under-construction resales (Arun 15 Dec).
        n_d = ('One' if len(fl) == 1 else str(len(fl))) if uc else n_txt
        p_d = (f': {rng[0]}{" a month" if kind == "rent" else ""}.' if any(money(l) for l in fl) else ', price on request.')
        desc = (f'{n_d} {label} for {word} in {name}, {where}{p_d} '
                + ('Under construction, direct from the owner. One advisor.' if uc else 'Checked with the owner, real photos, one advisor.'))[:160]
        crumbs = [('Home', '/'), (names[0], purl), (f'{label} for {word}', path)]
        faqs = [(f'What is the {"rent" if kind == "rent" else "price"} of a {label} in {names[0]}?',
                 (f'Our verified {label} for {word} is at {rng[0]}{" a month" if kind == "rent" else ""}. ' if money(fl[0]) else f'Our {"owner-direct" if uc else "verified"} {label} for {word} is priced on request. ')
                 + (f'Across the society, a {label} typically asks {sp[0][0]}; most ads ask {sp[0][1]}.' if sp else ('We confirm the latest figure with the owner for you.' if uc else 'We confirm the latest figure with the owner before your visit.')))]
        faqs += faqs_for(kind, names[0], None)[1:]
        written += page(tpl, path, title, desc, crumbs, f'{label} Flats for {"Rent" if kind == "rent" else "Sale"} in {name}', f'Gurugram · {where}',
                        lede, facts, sections, faqs, f'Hi Family&Flats, I am looking for a {label} for {word} in {names[0]}. ', None)
        live.append(path)
    # Pages made before that no longer have a flat: delete, 301 to the society page, drop from the sitemap.
    try:
        made = set(json.load(open(BHK_MANIFEST)))
    except Exception:
        made = set()
    made |= set(live)
    gone = sorted(made - set(live))
    for p in gone:
        d = os.path.join(ROOT, p.strip('/'))
        if os.path.exists(os.path.join(d, 'index.html')):
            written += 1  # a removal counts as a change: flat breadcrumbs must be rebuilt
            os.remove(os.path.join(d, 'index.html'))
            if not os.listdir(d):
                os.rmdir(d)
    open(BHK_MANIFEST, 'w', encoding='utf-8').write(json.dumps(sorted(made), indent=1) + '\n')
    ht = os.path.join(ROOT, '.htaccess')
    raw = open(ht, encoding='utf-8').read()
    rules = '\n'.join(f'RewriteRule ^{re.escape(p.strip("/"))}/?$ {p.rsplit("/", 2)[0]}/ [R=301,L]' for p in gone)
    block = f'{HT_S}\n# Society BHK pages with no live verified flat right now: 301 to the society page.\n{rules}\n{HT_E}'
    if HT_S in raw:
        nxt = re.sub(re.escape(HT_S) + r'.*?' + re.escape(HT_E), lambda m: block, raw, count=1, flags=re.S)
    else:
        anchor = 'RewriteRule ^projects/ireovictoryvalley/?$ /projects/ireo-victory-valley/ [R=301,L]\n'
        nxt = raw.replace(anchor, anchor + block + '\n', 1)
    if nxt != raw:
        open(ht, 'w', encoding='utf-8', newline='').write(nxt)
    # Society page: a small 'By size' row linking to its live BHK pages, before the quick answers.
    S, END = '<!-- ff-bhk-links:start (generated by scripts/generate-area-pages.py) -->', '<!-- ff-bhk-links:end -->'
    by_proj = {}
    for p in live:
        by_proj.setdefault(p.rsplit('/', 2)[0] + '/', []).append(p)
    for purl in {p.rsplit('/', 2)[0] + '/' for p in made} | set(by_proj):
        f = os.path.join(ROOT, purl.strip('/'), 'index.html')
        if not os.path.exists(f):
            continue
        raw = open(f, encoding='utf-8').read()
        links = ''.join(f'<a class="ffbl" href="{E(p)}">{E(re.sub(r"-", " ", p.rsplit("/", 2)[1]).replace(" bhk", " BHK").replace("penthouse", "Penthouse"))}</a>' for p in sorted(by_proj.get(purl, [])))
        block = (f'{S}<nav aria-label="Flats by size" style="max-width:1180px;margin:0 auto 8px;padding:0 max(16px,env(safe-area-inset-left,0px))">'
                 '<style>.ffbl{display:inline-flex;align-items:center;min-height:40px;padding:0 16px;margin:6px 8px 0 0;border:1px solid #d9dee5;border-radius:999px;font-weight:700;color:#0b1b33;text-decoration:none;background:#fff}</style>'
                 f'<h2 style="font-size:20px;margin:0 0 4px">Flats by size</h2>{links}</nav>{END}\n') if links else f'{S}{END}\n'
        anchor = '<!-- ff-quick-answers:start'
        if S in raw:
            nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END) + r'\n?', lambda m: block, raw, count=1, flags=re.S)
        elif anchor in raw:
            nxt = raw.replace(anchor, block + '  ' + anchor, 1)
        else:
            continue
        if nxt != raw:
            open(f, 'w', encoding='utf-8', newline='').write(nxt)
    sm = os.path.join(ROOT, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    for p in gone:
        s = re.sub(r'\n?[ \t]*<url>\s*<loc>' + re.escape(SITE + p) + r'</loc>.*?</url>', '', s, flags=re.S)
    open(sm, 'w', encoding='utf-8', newline='').write(s)
    return live, gone, written


def main():
    tpl = open(os.path.join(ROOT, 'locations/golf-course-extension-road-gurugram/index.html'), encoding='utf-8-sig').read()
    fl_all = listings()
    groups = {}
    for l in fl_all:
        r = road_of(l)
        if not r:
            continue
        k, n = kind_of(l), bhk_of(l)
        groups.setdefault((k, r, None), []).append(l)
        if n:
            groups.setdefault((k, r, n), []).append(l)
    keys = set(groups) | existing_pages()
    for k in list(keys):  # a size page always has its road page
        keys.add((k[0], k[1], None))
    sort = lambda fl, kind: sorted(fl, key=lambda l: (-money(l) if kind == 'rent' else -money(l), l.get('project', '')))
    written, urls = 0, []

    for kind, road, n in sorted(keys, key=lambda k: (k[0], k[1], k[2] or 0)):
        fl = sort(groups.get((kind, road, n), []), kind)
        rname, intro = ROADS[road]
        _, Word, word = WORD[kind]
        sizes = sorted({x[2] for x in keys if x[0] == kind and x[1] == road and x[2]})
        other = 'sale' if kind == 'rent' else 'rent'
        what = f'{n} BHK flats' if n else 'Flats'
        h1 = f'{what} for {word} on {rname}, Gurgaon'
        title = f'{what} for {Word} on {rname}, Gurgaon'   # 19 Dec: no brand tail, Google cuts at ~60
        pr, pr_lbl = price_range(fl, kind)
        n_uc = sum(1 for l in fl if l.get('underConstruction'))
        if n_uc:
            n_ok = len(fl) - n_uc
            desc = fit(f'{what} for {word} on {rname}, Gurgaon: ' + (f'{n_ok} verified ({pr} asking) and ' if n_ok else '')
                       + f'{n_uc} under-construction resale direct from the owner.', 'One advisor.')
        else:
            desc = fit(f'Verified {what.lower() if not n else what} for {word} on {rname}, Gurgaon'
                       + (f': {len(fl)} available now, {pr} {pr_lbl}.' if fl else '.'),
                       'Real photos, one advisor.', 'Visits arranged by Family&Flats.')
        crumbs = [('Home', '/'), (f'Flats for {word}', url(kind)), (rname, url(kind, road))] + ([(f'{n} BHK', url(kind, road, n))] if n else [])
        facts = [(str(len(fl)), 'flats now' if n_uc else 'verified flats now'), (pr, pr_lbl), (str(len(projects_of(fl))), 'societies')]
        size_chips = chips([(f'All sizes', url(kind, road), n is None)] + [(f'{s} BHK', url(kind, road, s), s == n) for s in sizes])
        swap = url(other, road, n) if (other, road, n) in keys else (url(other, road) if (other, road, None) in keys else None)
        lede = (f'{intro} {UC_LINE if n_uc else "Every flat below is verified by Family&Flats with real photos."} One advisor handles the visits, negotiation, '
                + ('agreement and handover.' if kind == 'rent' else 'papers and registry.'))
        grid = ''.join(card(l) for l in fl) or (f'<p>No {what.lower() if not n else what} for {word} on {rname} on our list right now. '
                                                'New verified flats are added every week. Tell us your budget and we check current homes with owners.</p>')
        projs = projects_of(fl)
        sections = f'''    <section class="ffloc-sec" aria-labelledby="ffa-flats">
      <h2 id="ffa-flats">{E(what)} for {word} available now</h2>
      <p class="ffloc-note">Asking {"rents" if kind == "rent" else "prices"}; we confirm {"rent" if kind == "rent" else "price"} and availability with the owner before your visit.</p>
      {size_chips}
      <div class="ffloc-flats" style="margin-top:18px">{grid}</div>
      <p class="ffloc-browse">{f'<a class="ffloc-btn ghost" href="{E(swap)}">{E(what)} for {WORD[other][2]} on {E(rname)}</a> ' if swap else ''}<a class="ffloc-btn ghost" href="{"/lease.html" if kind == "rent" else "/sale.html"}">All homes for {word}</a></p>
    </section>
''' + (f'''    <section class="ffloc-sec" aria-labelledby="ffa-soc">
      <h2 id="ffa-soc">Societies on this page</h2>
      <p class="ffloc-note">Each guide covers the society, its flat sizes, and our verified flats there.</p>
      <div class="ffloc-projs">{"".join(project_link(p) for p in projs)}</div>
      {'<p class="ffloc-browse"><a class="ffloc-btn ghost" href="/locations/golf-course-extension-road-gurugram/">All projects on Golf Course Extension Road</a></p>' if road == 'golf-course-extension-road' else ''}
    </section>
''' if projs else '')
        if not n:
            rows = ''
            for s_ in sizes:
                fl_s = groups.get((kind, road, s_), [])
                if fl_s:
                    p_, _ = price_range(fl_s, kind)
                    rows += f'<tr><td><a href="{url(kind, road, s_)}">{s_} BHK</a></td><td>{len(fl_s)}</td><td>{E(p_)}</td></tr>'
            if rows:
                sections += f'''    <section class="ffloc-sec" aria-labelledby="ffa-size">
      <h2 id="ffa-size">{"Rents" if kind == "rent" else "Asking prices"} by size on {E(rname)}</h2>
      <p class="ffloc-note">From the {'' if n_uc else 'verified '}flats on our list today; it changes as flats are {"rented" if kind == "rent" else "sold"} and added.</p>
      <div style="overflow-x:auto"><table class="ffa-size-t" style="border-collapse:collapse;width:100%;max-width:640px"><thead><tr><th style="text-align:left;padding:8px">Size</th><th style="text-align:left;padding:8px">Flats now</th><th style="text-align:left;padding:8px">{"Rent a month" if kind == "rent" else "Asking price"}</th></tr></thead><tbody>{rows.replace('<td>', '<td style="padding:8px;border-top:1px solid rgba(0,0,0,.1)">')}</tbody></table></div>
    </section>
'''
            g = GUIDE.get(road)
            if g:
                sections += f'''    <section class="ffloc-sec" aria-labelledby="ffa-guide">
      <h2 id="ffa-guide">Living on {E(rname)}: a short guide</h2>
      {"".join(f'<h3 style="margin:16px 0 6px;font-size:1.05rem">{E(h)}</h3><p style="margin:0;line-height:1.6">{E(t)}</p>' for h, t in g)}
    </section>
'''
        enquiry = f'Hi Family&Flats, I am looking for {what.lower() if not n else what} for {word} on {rname}. Budget: '
        og = next((l['image'] for l in fl if l.get('image')), None)
        written += page(tpl, url(kind, road, n), title, desc, crumbs, h1, f'Gurugram · {rname}', lede, facts, sections,
                        faqs_for(kind, rname, n, bool(n_uc)), enquiry, og)
        urls.append(url(kind, road, n))

    # Hub pages: /flats/ and /flats/rent/, /flats/sale/
    for kind in (None, 'rent', 'sale'):
        kinds = [kind] if kind else ['rent', 'sale']
        blocks = ''
        total = 0
        for k in kinds:
            _, Word, word = WORD[k]
            roads = sorted({x[1] for x in keys if x[0] == k}, key=lambda r: list(ROADS).index(r))
            items = []
            for r in roads:
                cnt = len(groups.get((k, r, None), []))
                total += cnt
                sizes = sorted({x[2] for x in keys if x[0] == k and x[1] == r and x[2]})
                items.append(f'<li><a href="{url(k, r)}"><b>Flats for {word} on {E(ROADS[r][0])}</b></a> · {cnt} now'
                             + (' · ' + ', '.join(f'<a href="{url(k, r, s)}">{s} BHK</a>' for s in sizes) if sizes else '') + '</li>')
            blocks += (f'''    <section class="ffloc-sec" aria-labelledby="ffa-{k}">
      <h2 id="ffa-{k}">Flats for {word}</h2>
      <ul class="ffa-hub" style="line-height:2;padding-left:20px;margin:0">{"".join(items)}</ul>
    </section>
''')
        h1 = ('Flats for Rent & Sale on Golf Course Road and Extension Road, Gurgaon' if not kind
              else f'Flats for {WORD[kind][1]} on Golf Course Road and Extension Road, Gurgaon')
        title = ('Flats for Rent & Sale, Golf Course Road & Extension, Gurgaon' if not kind
                 else f'Flats for {WORD[kind][1]} on Golf Course Road & Extension, Gurgaon')
        hub_desc = {None: 'Verified flats for rent and sale on Golf Course Road and Golf Course Extension Road, Gurgaon, by road and BHK. ',
                    'rent': 'Verified flats for rent on Golf Course Road and Golf Course Extension Road, Gurgaon, by road and BHK. ',
                    'sale': 'Verified resale flats on Golf Course Road and Golf Course Extension Road, Gurgaon, by road and BHK. '}[kind]
        hub_uc = any(l.get('underConstruction') for (k, r, s), v in groups.items() if k in kinds for l in v)
        if hub_uc:
            hub_desc = hub_desc.replace('Verified resale', 'Resale').replace('Verified flats', 'Flats')
        desc = (hub_desc + 'Real photos, one advisor.')[:160]
        crumbs = [('Home', '/')] + ([('Flats', '/flats/')] if not kind else [(f'Flats for {WORD[kind][2]}', url(kind))])
        if not kind:
            crumbs = [('Home', '/'), ('Flats by area', '/flats/')]
        facts = [(str(total), 'flats now' if hub_uc else 'verified flats now'), (str(len(ROADS)), 'roads covered'), ('2012', 'working since')]
        lede = ('Pick a road and a size. ' + UC_LINE + ' One advisor handles the visits and papers.' if hub_uc
                else 'Pick a road and a size. Every flat is verified by Family&Flats with real photos, and one advisor handles the visits and papers.')
        blocks += '''    <section class="ffloc-sec" aria-labelledby="ffa-cmp">
      <h2 id="ffa-cmp">Golf Course Road or Golf Course Extension Road?</h2>
      <p style="line-height:1.6;max-width:760px"><b>Golf Course Road</b> (DLF Phase 5, Sectors 42 to 56) is the established address: shortest drive to Cyber City, Rapid Metro on the road, older premium societies. <b>Golf Course Extension Road</b> (Sectors 58 to 69) has newer, larger flats in gated societies with bigger clubhouses and green areas, usually at a lower rent or price per square foot, 10 to 20 minutes further out. Tell us where you work and where the children study, and we suggest the societies that fit.</p>
    </section>
'''
        written += page(tpl, url(kind), title, desc, crumbs, h1, 'Gurugram', lede, facts, blocks,
                        faqs_for(kind or 'rent', 'Golf Course Road and Extension Road', uc=hub_uc),
                        'Hi Family&Flats, I am looking for a flat on Golf Course Road / Extension Road. Budget: ', None)
        urls.append(url(kind))

    links = flat_links(fl_all)
    qa = quick_answers(fl_all, keys)
    qa += price_answers([l.get('projectSlug') for l in fl_all])
    home = home_links(keys, groups)
    # 22 Dec 2026 (Arun "merge VV"): the rent & price report now lives on the project page itself (#prices,
    # scripts/society-price-section.py); the old report URL 301s there. One strong page per society.
    report = 0
    global BEFORE_BHK
    BEFORE_BHK = {p for p in (json.load(open(BHK_MANIFEST)) if os.path.exists(BHK_MANIFEST) else []) if os.path.exists(os.path.join(ROOT, p.strip('/'), 'index.html'))}
    bhk_live, bhk_gone, bhk_written = society_bhk_pages(tpl, fl_all)
    urls += bhk_live
    created = sum(1 for p in bhk_live if p not in BEFORE_BHK)
    print(f'SOCIETY_BHK_PAGES live={len(bhk_live)} redirected={len(bhk_gone)} written={bhk_written} set_changed={int(created > 0 or any(p in BEFORE_BHK for p in bhk_gone))}')
    llms = llms_txt(fl_all, keys)
    sm = os.path.join(ROOT, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    add = ''.join(f'  <url><loc>{SITE}{u}</loc><changefreq>daily</changefreq><priority>0.8</priority></url>\n' for u in urls if f'<loc>{SITE}{u}</loc>' not in s)
    if add:
        open(sm, 'w', encoding='utf-8', newline='').write(s.replace('</urlset>', add + '</urlset>', 1))
    print(f'AREA_PAGES_DONE pages={len(urls)} written={written} flat_links={links} quick_answers={qa} home={home} report={report} llms={llms} sitemap_added={add.count("<url>")}')


if __name__ == '__main__':
    main()
