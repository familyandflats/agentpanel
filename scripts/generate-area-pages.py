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
    return (f'<a class="ffloc-flat" href="{E(l.get("detailUrl"))}">{img}<span class="ffloc-tag">For {kind} · verified</span>'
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
    fx = ''.join(f'<div{" style=\"grid-column:span 2\"" if b.startswith("₹") else ""}><b style="white-space:nowrap">{E(b)}</b><span>{E(s)}</span></div>' for b, s in facts)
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


def faqs_for(kind, road_name, n=None):
    what = f'{n} BHK flats' if n else 'flats'
    if kind == 'rent':
        return [
            (f'Are these {what} on {road_name} verified?', 'Yes. Every flat on this page has been checked by our team with the owner side, with real photos. We confirm the rent and availability again before your visit.'),
            ('Can you find a flat that is not listed here?', 'Yes. Many good homes are rented before they are advertised. Tell us the society, BHK, furnishing and budget, and we check current homes with owners.'),
            ('Do you help with the agreement and move-in?', 'Yes. One advisor handles the shortlist, visits, negotiation, rent agreement, police verification and handover.'),
        ]
    return [
        (f'Are these {what} on {road_name} verified?', 'Yes. Every flat on this page has been checked by our team with the owner side. We confirm the price and papers again before your visit.'),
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
        qa.append((f'Which flats does Family&Flats have in {name} right now?', f'<ul style="margin:6px 0 0;padding-left:20px">{items}</ul><p>Checked {month}. Every flat is verified with the owner side, with real photos.</p>'))
        for l in fl:
            n = bhk_of(l)
            if not n or not money(l):
                continue
            k = kind_of(l)
            pn = l.get('project')
            q = f'What is the {"rent" if k == "rent" else "price"} of a {n} BHK in {pn}?'
            a = (f'Our verified {n} BHK {"for rent" if k == "rent" else "for sale"} in {pn} is listed at {nice_price(l)} ({month}). '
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
    lines += ['', '## Verified flats available now']
    for l in sorted(fl_all, key=lambda l: (kind_of(l), l.get('project', ''))):
        bhk = re.sub(r'(\d)\s*BHK', r'\1 BHK', str(l.get('bhk', '')))
        loc = re.sub(r',\s*Gurugram$', '', str(l.get('location', '')))
        lines.append(f'- {bhk} for {kind_of(l)} in {l.get("project")}, {loc}: {nice_price(l)}. {SITE}{l["detailUrl"]}')
    lines += ['', '## Project guides']
    seen = set()
    for l in fl_all:
        u = l.get('projectUrl')
        if u and u not in seen and os.path.exists(os.path.join(ROOT, u.strip('/'), 'index.html')):
            seen.add(u)
            names = ' and '.join(dict.fromkeys(x.get('project') for x in fl_all if x.get('projectUrl') == u))
            lines.append(f'- {names}: {SITE}{u}')
    block = S + '\n' + '\n'.join(lines) + '\n' + END
    nxt = re.sub(re.escape(S) + r'.*?' + re.escape(END), lambda m: block, raw, count=1, flags=re.S) if S in raw else raw.rstrip('\n') + '\n\n' + block + '\n'
    if nxt != raw:
        open(f, 'w', encoding='utf-8', newline='\n').write(nxt)
        return 1
    return 0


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
        title = f'{what} for {Word} on {rname}, Gurgaon | Family&Flats'
        pr, pr_lbl = price_range(fl, kind)
        desc = (f'Verified {what.lower() if not n else what} for {word} on {rname}, Gurgaon'
                + (f': {len(fl)} available now, {pr} {pr_lbl}.' if fl else '.') + ' Real photos, one advisor, visits arranged by Family&Flats.')[:160]
        crumbs = [('Home', '/'), (f'Flats for {word}', url(kind)), (rname, url(kind, road))] + ([(f'{n} BHK', url(kind, road, n))] if n else [])
        facts = [(str(len(fl)), 'verified flats now'), (pr, pr_lbl), (str(len(projects_of(fl))), 'societies')]
        size_chips = chips([(f'All sizes', url(kind, road), n is None)] + [(f'{s} BHK', url(kind, road, s), s == n) for s in sizes])
        swap = url(other, road, n) if (other, road, n) in keys else (url(other, road) if (other, road, None) in keys else None)
        lede = (f'{intro} Every flat below is verified by Family&Flats with real photos. One advisor handles the visits, negotiation, '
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
        enquiry = f'Hi Family&Flats, I am looking for {what.lower() if not n else what} for {word} on {rname}. Budget: '
        og = next((l['image'] for l in fl if l.get('image')), None)
        written += page(tpl, url(kind, road, n), title, desc, crumbs, h1, f'Gurugram · {rname}', lede, facts, sections,
                        faqs_for(kind, rname, n), enquiry, og)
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
        title = ('Flats for Rent & Sale on Golf Course Road and Extension Road, Gurgaon' if not kind
                 else f'Flats for {WORD[kind][1]} on Golf Course Road and Extension Road, Gurgaon')
        h1 = title
        desc = ('Verified flats on Golf Course Road, Golf Course Extension Road and the Southern Peripheral Road, Gurgaon, by area and size. '
                'Real photos, one advisor.')[:160]
        crumbs = [('Home', '/')] + ([('Flats', '/flats/')] if not kind else [(f'Flats for {WORD[kind][2]}', url(kind))])
        if not kind:
            crumbs = [('Home', '/'), ('Flats by area', '/flats/')]
        facts = [(str(total), 'verified flats now'), (str(len(ROADS)), 'roads covered'), ('2012', 'working since')]
        lede = 'Pick a road and a size. Every flat is verified by Family&Flats with real photos, and one advisor handles the visits and papers.'
        written += page(tpl, url(kind), title + ' | Family&Flats', desc, crumbs, h1, 'Gurugram', lede, facts, blocks,
                        faqs_for(kind or 'rent', 'Golf Course Road and Extension Road'),
                        'Hi Family&Flats, I am looking for a flat on Golf Course Road / Extension Road. Budget: ', None)
        urls.append(url(kind))

    links = flat_links(fl_all)
    qa = quick_answers(fl_all, keys)
    llms = llms_txt(fl_all, keys)
    sm = os.path.join(ROOT, 'sitemap.xml')
    s = open(sm, encoding='utf-8').read()
    add = ''.join(f'  <url><loc>{SITE}{u}</loc><changefreq>daily</changefreq><priority>0.8</priority></url>\n' for u in urls if f'<loc>{SITE}{u}</loc>' not in s)
    if add:
        open(sm, 'w', encoding='utf-8', newline='').write(s.replace('</urlset>', add + '</urlset>', 1))
    print(f'AREA_PAGES_DONE pages={len(urls)} written={written} flat_links={links} quick_answers={qa} llms={llms} sitemap_added={add.count("<url>")}')


if __name__ == '__main__':
    main()
