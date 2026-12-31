#!/usr/bin/env python3
"""Family&Flats: project pages on Golf Course Extension Road in the IREO Victory Valley design.

  python scripts/generate-project-pages.py                 write every project in scripts/project-pages.json
  python scripts/generate-project-pages.py ireo-grand-arch   only that project
  python scripts/generate-project-pages.py --check         report pages that are out of date (exit 1)
  python scripts/generate-project-pages.py --out DIR       write to DIR instead (preview)

Uses the Victory Valley page's own styles and scripts (hero collage + photo viewer, FAQ accordion,
enquiry form), so every project page looks the same. Facts come only from scripts/project-pages.json.
Afterwards run inject-shell.py --apply (rule 2.9), then the deploy check.
"""
import hashlib, html, json, os, re, sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://familyandflats.com'
WA = '919319305800'
V = 'pj4'
STAGES = {
    'new-launch': ('New launch', 'vvb-pill-new'),
    'under-construction': ('Under construction', 'vvb-pill-uc'),
    'possession': ('Possession started', 'vvb-pill-pos'),
    'ready': ('Ready to move', 'vvb-pill-good'),
}
E = lambda s: html.escape(str(s or ''), quote=True)
args = [a for a in sys.argv[1:]]
CHECK = '--check' in args
OUT = args[args.index('--out') + 1] if '--out' in args else None
only = [a for a in args if not a.startswith('--') and a != OUT]

data = json.load(open(os.path.join(ROOT, 'scripts', 'project-pages.json'), encoding='utf-8'))['projects']
# The Victory Valley page keeps part of its look in <style> blocks in its <head>: copy them, so both pages stay the same.
_vv = open(os.path.join(ROOT, 'projects/ireo-victory-valley/index.html'), encoding='utf-8').read()
VV_STYLES = '\n'.join(re.findall(r'<style[^>]*>.*?</style>', _vv.split('</head>')[0], re.S))


def fit_desc(d, n=160):
    """SEO 18 Dec 2026: Google shows about 160 characters. Never cut a word in half (the old [:160] left
    "photos before you v", "verified by Fam"): keep whole sentences that fit, else stop at the last whole word."""
    d = d.strip()
    if len(d) <= n:
        return d
    cut = d[:n]
    end = cut.rfind('. ')
    if end >= 90:
        return d[:end + 1].strip()
    return cut[:cut.rfind(' ')].rstrip(' ,;:-\u2013&') + '.'


def road_projects():
    """sector -> [(url, name, meta, img)] from the Golf Course Extension Road page."""
    s = open(os.path.join(ROOT, 'locations/golf-course-extension-road-gurugram/index.html'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'<div class="ffloc-sector" id="sector-([0-9a-z]+)">(.*?)</div>\s*</div>', s, re.S):
        sec = m.group(1).upper()
        for c in re.finditer(r'<a class="ffloc-proj[^"]*" href="([^"]+)">(.*?)</a>', m.group(2), re.S):
            img = re.search(r'<img src="([^"]+)"', c.group(2))
            b = re.search(r'<b>(.*?)</b>', c.group(2))
            meta = re.search(r'</b><span>(.*?)</span>', c.group(2))
            out.setdefault(sec, []).append((c.group(1), html.unescape(b.group(1)) if b else '', html.unescape(meta.group(1)) if meta else '', img.group(1) if img else ''))
    return out


def sec_num(s):
    m = re.match(r'(\d+)([A-Z]?)', s)
    return int(m.group(1)) + (0.5 if m.group(2) else 0) if m else 999


def nearby(slug, sector, road, n=6):
    rows = []
    for sec, items in road.items():
        for it in items:
            if it[0].strip('/').split('/')[-1] == slug or data.get(it[0].strip('/').split('/')[-1], {}).get('noindex'):  # nearby boxes link only to pages Google may show
                continue
            rows.append((abs(sec_num(sec) - sec_num(sector)), sec_num(sec), sec, it))
    rows.sort(key=lambda r: (r[0], r[1], r[3][1]))
    return [(r[2],) + r[3] for r in rows[:n]]


def photo(slug, f, alt):
    rel = f'projects/{slug}/images/{f}'
    p = os.path.join(ROOT, rel)
    im = Image.open(p)
    w, h = im.size
    small = None
    if w > 900:  # an 800 px copy for tiles and phones, like the Victory Valley photos
        base, ext = os.path.splitext(f)
        sf = f'{base}-800.jpg'
        sp = os.path.join(ROOT, f'projects/{slug}/images/{sf}')
        if not os.path.exists(sp) and not CHECK and not OUT:
            im.convert('RGB').resize((800, round(h * 800 / w))).save(sp, quality=82, optimize=True, progressive=True)
        if os.path.exists(sp) or OUT:
            small = f'/projects/{slug}/images/{sf}'
    return {'src': '/' + rel, 'w': w, 'h': h, 'alt': alt, 'sm': small or '/' + rel}


STAGE_WORD = {'ready': 'ready-to-move', 'possession': 'newly completed', 'under-construction': 'under-construction', 'new-launch': 'newly launched'}
HELP = [["fa-camera", "Photos before you visit", "Current photos or a video of the actual flat on WhatsApp."],
        ["fa-user-check", "Checked with the owner", "Availability, floor and price confirmed before any visit."],
        ["fa-scale-balanced", "Price context", "What similar homes in the project ask and sell for."],
        ["fa-handshake", "One advisor to closing", "Visit, negotiation and paperwork with one Family&Flats advisor."]]


def bhk_text(b):
    return ', '.join(b[:-1]) + ' and ' + b[-1] if len(b) > 1 else (b[0] if b else '')


def are_ads():
    """Anant Raj Estate ads (assets/data/anant-raj-ads.js), minus the same held-back misreads as the Buy/Rent pages."""
    src = open(os.path.join(ROOT, 'assets/data/anant-raj-ads.js'), encoding='utf-8').read()
    ads = json.loads(src[src.index('['):src.rindex(']') + 1])
    out = []
    for a in ads:
        if a['kind'] == 'Plot' and a.get('cr') and a.get('plot') and not (2 <= a['cr'] * 100 / a['plot'] <= 5):
            continue
        if a['kind'] == 'Independent floor' and a.get('bhk') == 1:
            continue
        out.append(a)
    return out, hashlib.md5(src.encode('utf-8')).hexdigest()[:8]


def agent_ads(slug):
    """Agent listings for a project page (assets/data/agent-ads-<slug>.js, written by publish_project_ads.py, 13 Nov 2026)."""
    f = os.path.join(ROOT, f'assets/data/agent-ads-{slug}.js')
    if not os.path.exists(f):
        return [], ''
    src = open(f, encoding='utf-8').read()
    return json.loads(src[src.index('concat([') + 7:src.rindex(']);') + 1]), hashlib.md5(src.encode('utf-8')).hexdigest()[:8]



_LISTINGS = None


def live_flats():
    """Every verified flat in assets/data/listings.js, read with node (14 Dec 2026: the old regex missed flats that
    have nested social / video blocks, so Princeton, Grand Arch, Luminare and Palm Drive showed "No listings")."""
    global _LISTINGS
    if _LISTINGS is None:
        import subprocess
        js = ("const vm=require('vm');const c={window:{}};vm.createContext(c);"
              "vm.runInContext(require('fs').readFileSync(0,'utf8'),c);process.stdout.write(JSON.stringify(c.window.FF_LISTINGS||[]))")
        src = open(os.path.join(ROOT, 'assets/data/listings.js'), encoding='utf-8-sig').read()
        out = subprocess.run(['node', '-e', js], input=src, capture_output=True, text=True, check=True).stdout
        _LISTINGS = [l for l in json.loads(out) if str(l.get('status', '')).startswith('Verified')]
    return _LISTINGS


def flats_for(slug):
    return [l for l in live_flats() if l.get('projectUrl', '').strip('/') == f'projects/{slug}' or l.get('projectSlug') == slug]


def own_flats(slug):
    """T0196: a project with no agent listings still lists our own verified flats (assets/data/listings.js)."""
    return bool(flats_for(slug))


FFV_CSS = ('<style>.ffv-list{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin:8px 0 14px}'
           '.ffv-card{display:flex;flex-direction:column;border:1px solid #e5e7eb;border-radius:14px;overflow:hidden;background:#fff;color:#111827;text-decoration:none}'
           '.ffv-card img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}.ffv-body{padding:12px 14px;display:flex;flex-direction:column;gap:4px}'
           '.ffv-tag{font-size:11px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#166534}.ffv-body strong{font-size:16px;line-height:1.3}'
           '.ffv-body span{font-size:13px;color:#4b5563}.ffv-body b{font-size:15px}.ffv-body em{font-style:normal;font-weight:700;color:#8a1414;margin-top:4px}</style>')


def flat_href(l):
    """The clean address (no .html): the .html form only redirects there (15 Dec 2026)."""
    return l.get('detailUrl') or ''


def flat_card(l):
    """One raw-HTML card per live flat, so Google sees and follows the link (SEO fix 3, 13 Dec 2026)."""
    head = re.sub(r'\s+in\s+.*$', '', str(l.get('title', ''))).replace(' on Sale', ' for Sale')
    head = re.sub(r'(\d)BHK', r'\1 BHK', head)
    where = re.sub(r',\s*Gurugram$', '', str(l.get('location', '')))
    price = str(l.get('price', '')).replace('Rs. ', '₹')
    size = re.sub(r'\s*Sq\.?\s*Ft\.?', ' sq ft', str(l.get('size', '')), flags=re.I).strip()
    if size and ',' not in size:
        try:
            size = f'{int(size.split()[0]):,} sq ft'
        except ValueError:
            pass
    img = l.get('image') or ''
    pic = f'<img src="{E(img)}" alt="{E(head)} in {E(l.get("project"))}" width="1080" height="810" loading="lazy" decoding="async">' if img else ''
    return (f'<a class="ffv-card" href="{E(flat_href(l))}">{pic}<div class="ffv-body"><span class="ffv-tag">{"Direct owner · under construction" if l.get("underConstruction") else "Verified by our team"}</span>'
            f'<strong>{E(head)}</strong><span>{E(l.get("project"))} · {E(where)}</span><b>{E(price)}' + (f' · {E(size)}' if size else '') +
            '</b><em>' + ('View flat details' if l.get('underConstruction') else 'View photos and video') + ' →</em></div></a>')


def verified_cards(slug):
    fl = [l for l in flats_for(slug) if l.get('image') or l.get('underConstruction')]
    if not fl:
        return ''
    return ('      <!-- ff-verified-flats: raw-HTML links to every live flat (SEO fix 3, kept by the generator from 14 Dec 2026) -->'
            + FFV_CSS + '<div class="ffv-list" data-ff-verified>' + ''.join(flat_card(l) for l in fl) + '</div>\n')

def file_v(rel):
    f = os.path.join(ROOT, rel)
    return hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] if os.path.exists(f) else V


def inv_js_v():
    f = os.path.join(ROOT, 'assets/js/ff-vv-inventory.js')
    return hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] if os.path.exists(f) else V


def are_texts(P):
    """Lead, about, facts and FAQs for Anant Raj Estate; price ranges are worked out from the listings on the page."""
    ads, _ = are_ads()
    fl = lambda b: [a['cr'] for a in ads if a['kind'] == 'Independent floor' and a['txn'] == 'Sale' and a.get('bhk') == b and a.get('cr')]
    rent = [a['rentL'] for a in ads if a['kind'] == 'Independent floor' and a['txn'] == 'Rent' and a.get('rentL')]
    rates = [a.get('rateL') or a['cr'] * 100 / a['plot'] for a in ads if a['kind'] == 'Plot' and (a.get('rateL') or (a.get('cr') and a.get('plot')))]
    sizes = [a['plot'] for a in ads if a['kind'] == 'Plot' and a.get('plot')]
    n = lambda k, t=None: sum(1 for a in ads if a['kind'] == k and (t is None or a['txn'] == t))
    num = lambda v: f"{v:.2f}".rstrip('0').rstrip('.')
    rng = lambda v: f"₹{num(min(v))}–{num(max(v))} Cr"
    faqs = [["Is Anant Raj Estate ready to move?", "Yes. Plots, floors and villas in Anant Raj Estate, Sector 63A, are delivered. It is a large plotted community: builders usually build about four floors on one plot, and each floor is sold or rented on its own. A newly built floor can still be unfinished, so Family&Flats confirms the stage of each home before you visit."]]
    if fl(3) or fl(4):
        faqs.append(["What is the price of an independent floor in Anant Raj Estate?", "In the listings on this page, " + " and ".join(f"{b} BHK floors are asked at about {rng(fl(b))}" for b in (3, 4) if fl(b)) + ". Plot size, floor, terrace rights and basement share change the price; Family&Flats confirms the final price with the owner side before your visit."])
    if rent:
        faqs.append(["What is the rent for a floor in Anant Raj Estate?", f"Floors listed for rent on this page are asked at about ₹{int(round(min(rent) * 1e5)):,}–{int(round(max(rent) * 1e5)):,} a month. Maintenance, deposit and furnishing terms vary; we confirm them before your visit."])
    if rates:
        faqs.append(["What is the price of a plot in Anant Raj Estate?", f"Plots on this page are asked at about ₹{min(rates):.2f}–{max(rates):.2f} lakh per sq yd. Plot sizes listed range from {min(sizes)} to {max(sizes)} sq yd. Corner, park-facing and road-width differences change the rate."])
    faqs += [["Where is Anant Raj Estate?", "Sector 63A on Golf Course Extension Road, Gurugram (Gurgaon), Haryana."],
             ["Can I see photos or a video before visiting?", "Yes. For serious enquiries, Family&Flats shares current photos or a video of the actual floor, villa or plot on WhatsApp, so you only visit what fits."],
             ["I own a floor in Anant Raj Estate. Can you help me sell or rent it?", "Yes. Share the block, plot size and floor with us on WhatsApp or in the form below. We suggest a realistic price and market it to verified buyers or tenants."],
             who_help(P['name'])]
    counts = f"{n('Independent floor', 'Sale')} floors for sale, {n('Independent floor', 'Rent')} for rent, {n('Plot')} plots and {n('Villa')} villas"
    lead = f"A ready plotted community by {P['developer']} in Sector 63A on Golf Course Extension Road. Listed now: {counts}. We check each one with the owner side before any visit."
    if not are_ads()[0]:   # 19 Dec 2026 (Head of SEO): broker ads are off the website; never print "Listed now: 0 floors ..."
        lead = (f"A ready plotted community by {P['developer']} in Sector 63A on Golf Course Extension Road, with independent floors, villas and plots. "
                "Tell us what you need; we check with owners and other agents on your behalf before any visit.")
    about = (f"Anant Raj Estate is a ready plotted community by {P['developer']} in Sector 63A on Golf Course Extension Road, Gurugram, with residential plots, villas and independent floors. "
             "On an independent floor plot a builder usually builds about four floors, and each is sold or rented on its own: upper ground (often with a basement share), middle floors and a top floor, sometimes with terrace rights. "
             + ("Listings come from agents' current offers, read and checked by Family&Flats; price on request means we get the price for you." if ads else (P.get('aboutExtra') or '') + " Details are from public listings; Family&Flats confirms them before any visit."))
    facts = [["Developer", P['developer']], ["Location", "Sector 63A, Golf Course Extension Road"], ["Size", P.get('size') or "Ask us"],
             ["Homes", "Independent floors, villas and plots"], ["Status", "Ready to move"], ["Completed", P.get('possession') or "Ask us"]]
    return lead, about, facts, faqs


def who_help(name, home='flat', uc=False):
    """28 Dec 2026: one closing question; before, 'Who do I deal with?' here and 'Who can help me' in the quick answers."""
    return [f"Who can help me {'buy' if uc else 'rent or buy'} a {home} in {name}?", "Family&Flats, a Gurgaon real estate advisory working since 2012 and rated 5.0 on Google by 100+ clients. We confirm availability with the owner, and one advisor handles the shortlist, visits, negotiation and papers. Call or WhatsApp +91 93193 05800."]


def texts(P):
    """Lead, about, facts and FAQs, written only from the facts in project-pages.json."""
    name, sec, dev, st = P['name'], P['sector'], P['developer'], P.get('stage') or ''
    rn = P.get('road') or 'Golf Course Extension Road'   # T0196: projects off the Extension (e.g. DLF Phase V, Golf Course Road)
    at = f' on {rn}' if rn == 'Golf Course Extension Road' else f', {rn}'
    homes = bhk_text(P['bhk']).replace(' BHK and', ' and').replace(' BHK,', ',') if P['bhk'] else ''
    kind = P.get('kind') or 'homes'
    if len(P['bhk']) > 1 and P['bhk'][-1] == 'Penthouse':  # not "2, 3, 4 and Penthouse apartments" (26 Dec 2026)
        nums = [b.replace(' BHK', '') for b in P['bhk'][:-1]]
        homes, kind = (', '.join(nums[:-1]) + ' and ' + nums[-1] if len(nums) > 1 else nums[0]) + ' BHK', kind + ' and penthouses'
    uc = st in ('under-construction', 'new-launch')
    word = STAGE_WORD.get(st, '')
    art = lambda w: ('an ' if w[:1] in 'aeiou' else 'a ') + w
    lead = f"{art(word + ' ' + dev) if word else art(dev)} project in Sector {sec}{at}: {homes} {kind}. "
    lead = lead[0].upper() + lead[1:]
    if uc:
        lead += "Buy from the developer or take over an existing booking; we share the current price and payment plan."
    else:
        lead += "Tell us what you need: we check current homes with owners and send photos before any visit."
    about = f"{name} is {art(word + ' residential') if word else 'a residential'} project by {dev} in Sector {sec}{at}, Gurugram. "
    if P.get('size'):
        about += f"{P['size']}. "
    about += f"Homes are {homes} {kind}. "
    if P.get('aboutExtra'):
        about += P['aboutExtra'] + ' '
    if st == 'possession':
        about += f"Possession has started ({P['possession']}), so homes are brand new, sold by first owners and by the developer where units are left. "
    elif uc:
        about += f"Expected possession: {P['possession']}. "
    about += "Details are from public listings and RERA filings; Family&Flats confirms them before any visit."
    label = STAGES.get(st, ('Ask us', ''))[0]
    # Same rows, in the same order, for every project in a category; a missing fact says "Ask us".
    facts = [["Developer", dev], ["Location", f"Sector {sec}, {rn}"],
             ["Size", P.get('size') or "Ask us"], ["Homes", f"{homes} {kind}"],
             ["Status", label if st else "Ask us for the current status"]]
    if st == 'ready':
        facts.append(["Completed", P.get('possession') or "Ask us"])
        if P.get('rera'):  # 27 Dec 2026 (Arun: "we will not publish anything without rera"): shown on ready pages too
            facts.append(["RERA no.", P['rera']])
    else:
        facts.append(["Possession", P.get('possession') or "Ask us"])
        facts.append(["RERA no.", P.get('rera') or "Ask us: we check it on HARERA"])
    faqs = []
    if st == 'ready':
        faqs.append([f"Is {name} ready to move?", f"Yes. Homes in the finished phases of {name}, Sector {sec}, Gurugram, are ready to move into, as resales and rentals. Some later phases may still be under construction, so Family&Flats confirms the stage of each home before you visit." if P.get('phased') else f"Yes. {name} is a completed project in Sector {sec}, Gurugram, so homes here are resales and rentals with no construction wait. Family&Flats confirms each home with the owner before you visit."])
    elif st == 'possession':
        faqs.append([f"Has possession started in {name}?", f"Yes. Possession started ({P['possession']}). Homes are brand new: some are sold or rented by first owners, and the developer may still have units. We confirm which before a visit."])
    elif uc:
        faqs.append([f"When is possession of {name}?", f"Expected possession: {P['possession']}. Dates can move, so we share the latest from the developer and the RERA filing before you book."])
        faqs.append([f"Can I buy a resale (transfer) in {name}?", "Yes. Some buyers sell their booking before possession. We check what they paid, what is still due to the developer and the transfer charges, so you compare it with a fresh booking."])
    else:
        faqs.append([f"What is the current status of {name}?", "Ask us: we confirm the current stage, possession and availability with the developer and owners before you visit."])
    if st != 'ready':
        faqs.append([f"What is the RERA number of {name}?", f"{P['rera']}. You can check it on the Haryana RERA (Gurugram) portal." if P.get('rera') else "We confirm the RERA registration on the Haryana RERA (Gurugram) portal and share it before you book."])
    faqs.append([f"What homes are there in {name}?", f"{homes} {kind}. Sizes, floors and views vary; tell us what you need and we share current options."])
    faqs.append([f"Where is {name}?", f"Sector {sec}{at}, Gurugram (Gurgaon), Haryana."])
    faqs.append(["Can I see photos or a video before visiting?", "Yes. For serious enquiries, Family&Flats shares current photos or a video of the actual home on WhatsApp, so you only visit the homes that fit."])
    if not uc:
        faqs.append([f"I own a {P.get('home', 'flat')} in {name}. Can you help me sell or rent it?", "Yes. Share the details privately and Family&Flats will suggest a realistic price, market it to verified buyers or tenants, and handle the enquiries."])
    else:
        faqs.append([f"I booked a {P.get('home', 'flat')} in {name}. Can you help me sell it?", "Yes. Share the size, what you have paid and what is still due. Family&Flats will suggest a realistic price, find a buyer and help with the transfer at the developer's office."])
    faqs.append(who_help(name, P.get('home', 'flat'), uc))
    return lead, about, facts, faqs


def near_block(name, near, title='Nearby on Golf Course Extension Road'):
    """'Nearby' cards: every society page, and The Corridors and Victory Valley from 24 Dec 2026 (Arun: "Victory Valley
    should also show nearby projects like uptown")."""
    return (f'''  <section class="section pjb-near" id="nearby" aria-labelledby="nearby-title">
    <div class="wrap">
      <h2 id="nearby-title">{E(title)}</h2>
      <p>Communities buyers often compare with {E(name)}.</p>
      <div class="pjb-near-grid">{''.join(f'<a href="{E(u)}">' + (f'<img src="{E(img)}" alt="" width="72" height="72" loading="lazy">' if img else f'<span class="pjb-mono" aria-hidden="true">{E("".join(w[0] for w in n.split()[:2]).upper())}</span>') + f'<span><b>{E(n)}</b><small>Sector {E(sec)} · {E(meta)}</small></span></a>' for sec, u, n, meta, img in near)}</div>
      <p class="pjb-also"><a href="/locations/golf-course-extension-road-gurugram/">All projects on Golf Course Extension Road</a></p>
    </div>
  </section>''' if near else '')


def vv_nearby(road):
    """Victory Valley has its own page (not built here): keep its Nearby block right after the owner form."""
    f = os.path.join(ROOT, 'projects/ireo-victory-valley/index.html')
    old = open(f, encoding='utf-8', newline='').read()
    t = old.replace('\r\n', '\n')
    t = re.sub(r'<!-- ff-nearby:start -->.*?<!-- ff-nearby:end -->\n\n?', '', t, flags=re.S)
    blk = '<!-- ff-nearby:start -->\n' + near_block('IREO Victory Valley', nearby('ireo-victory-valley', '67', road)) + '\n<!-- ff-nearby:end -->\n\n'
    a = '<section class="section" id="enquire">'
    assert t.count(a) == 1
    t = t.replace(a, blk + a, 1)
    link = f'<link rel="stylesheet" href="/assets/css/ff-project-b.css?v={file_v("assets/css/ff-project-b.css")}">\n'
    t = re.sub(r'<link rel="stylesheet" href="/assets/css/ff-project-b\.css[^>]*>\n', '', t)
    t = t.replace('</head>', link + '</head>', 1)
    if '\r\n' in old:
        t = t.replace('\n', '\r\n')
    if t != old and not CHECK and not OUT:
        open(f, 'w', encoding='utf-8', newline='').write(t)
        print('WROTE projects/ireo-victory-valley/index.html (nearby)')
    return t != old


def psf_text(sale):
    """26 Dec 2026: lowest to highest rate in the table (before: first row to last row, which could read "21,000 to 19,800"
    or leave out the highest one). Rows without a rate are skipped; no rate at all = no sentence."""
    rates = sorted({r[3] for r in sale if len(r) >= 5 and re.search(r'\d', r[3])}, key=lambda x: int(re.sub(r'\D', '', x)))
    return '' if not rates else f". That is about {rates[0]}{' to ' + rates[-1] if len(rates) > 1 else ''} per sq ft"


def rupees(n):
    return f'\u20b9{n / 100000:.2f} L' if n >= 100000 else f'\u20b9{n / 1000:.0f}k'


def monthly_cost(name, P, rent):
    """26 Dec 2026: "maintenance": {"low", "high"} in project-pages.json = the listed rate per sq ft a month. The monthly
    total is worked out from the rent table of the same page, so it always follows the published rents."""
    m, rows = P.get('maintenance'), []
    for r in rent:
        v = re.match(r'\u20b9([\d.]+)(k| L)$', r[1])
        z = re.match(r'([\d,]+) sq ft', r[3]) if len(r) > 3 else None
        if v and z:
            a = float(v[1]) * (1000 if v[2] == 'k' else 100000)
            c = round(int(z[1].replace(',', '')) * (m['low'] + m['high']) / 2 / 100) * 100 if m else 0
            rows.append((r[0], c, a + c))
    if not (m and rows):
        return []
    join = lambda x: ', '.join(x[:-1]) + ' and ' + x[-1] if len(x) > 1 else x[0]
    return [[f"What are the maintenance charges in {name}, and what is the total per month?",
             f"Maintenance is listed at about \u20b9{m['low']:g} to \u20b9{m['high']:g} per sq ft a month, before GST. That is about " + join([f'\u20b9{c:,} for a {b}' for b, c, _ in rows])
             + ". Together with the typical rent, plan about " + join([f'{rupees(t)} for a {b}' for b, _, t in rows])
             + " a month, plus electricity. The society can change the rate, and some owners include maintenance in the rent, so we confirm both for the flat you choose."]]


def price_faqs(slug, P):
    """24 Dec 2026 (Arun: "either combine them give best questions"): the price, rent and size questions Victory Valley
    has, for every society in the photo design whose page carries a price table. Figures are read from that table."""
    f = os.path.join(ROOT, 'projects', slug, 'index.html')
    if not P.get('fullFaq'):
        return []
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', open(f, encoding='utf-8').read(), re.S) if os.path.exists(f) else None
    name, rent, sale, when = P['name'], [], [], ''
    if m:
        sec = m.group(0)
        strip = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x)).replace('/month', '').strip()
        tab = lambda h: [[strip(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in re.findall(r'<tr>(<td.*?)</tr>', (re.search(h + r'</h3>.*?</table>', sec, re.S) or [''])[0], re.S)]
        when = (re.search(r'read between (.+?)\. ', sec) or ['', ''])[1]
        rent, sale = tab('Monthly rent'), tab('Asking price to buy')
    out = []
    uc = P.get('stage') in ('under-construction', 'new-launch')
    if sale:
        out.append([f"What is the price of {P.get("home", "flat")}s in {name}?", '; '.join(f'{r[0]} typically about {r[1]}, most ads {r[2]}' for r in sale) + psf_text(sale) + f". These are asking prices from broker ads read between {when}; the final price depends on floor, view, condition and negotiation."])
    else:
        out.append([f"What is the price of {P.get('home', 'flat')}s in {name}?", f"We do not have enough recent ads to publish a fair price for {name} yet, and we never guess. Tell us the size you want and we check today's " + ("asking price with owners reselling a booking." if P.get('resaleOnly') else "price with the developer, or with an owner reselling a booking." if uc else "asking price with the owner.")])
    if uc:
        pass  # no rent question before the society is ready (founder 30 Dec 2026 15:53)
    elif rent:
        out.append([f"What is the rent for a {P.get("home", "flat")} in {name}?", '; '.join(f'{r[0]} typically about {r[1]} a month, most ads {r[2]}' for r in rent) + ". Furnishing, floor and view change the rent. Ask us and we confirm the current figure with the owner."])
        out += monthly_cost(name, P, rent)
    else:
        out.append([f"What is the rent for a {P.get('home', 'flat')} in {name}?", f"We do not have enough recent rental ads to publish a fair rent for {name} yet, and we never guess. Tell us the size you want and we check today's rent with the owner."])
    if P.get('sizesText'):
        out.append([f"What flat sizes are available in {name}?", P['sizesText']])
    if uc:
        out.append([f"What else should I budget for in {name}?", "GST on an under-construction home where it applies, stamp duty and registration, the developer's other charges (club, parking, maintenance deposit), the transfer charge if you buy an existing booking, and our service fee. We share the exact figures for the home you choose before you decide."])
        return out
    out.append([f"What else should I budget for in {name}?", "To buy: stamp duty, registration, society transfer charges and our service fee. To rent: the security deposit, monthly maintenance if it is not included, and our service fee. We share the exact figures for the flat you choose before you decide."])
    return out


def page(slug, P, road):
    name, sector = P['name'], P['sector']
    road_name = P.get('road') or 'Golf Course Extension Road'
    on_gce = road_name == 'Golf Course Extension Road'
    st = P.get('stage') or ''
    uc = st in ('under-construction', 'new-launch')
    url = f'{SITE}/projects/{slug}/'
    stage = STAGES.get(st)
    are = P.get('inventory') == 'are'
    lead, about, facts, faqs = are_texts(P) if are else texts(P)
    if are:
        ads_, _ = are_ads()
        cnt = lambda k, t=None: sum(1 for a in ads_ if a['kind'] == k and (t is None or a['txn'] == t))
        f3 = [a['cr'] for a in ads_ if a['kind'] == 'Independent floor' and a['txn'] == 'Sale' and a.get('bhk') == 3 and a.get('cr')]
        P = dict(P, glance=P.get('glance') or [["Developer", P['developer']], ["Homes", "Independent floors, villas and plots"],
                                              ["Listed now", f"{len(ads_)} floors, villas and plots" if ads_ else "On request"], ["Sector", "63A, Golf Course Extension Road"]],
                 desc=P.get('desc') or ("Anant Raj Estate, Sector 63A, Golf Course Extension Road, Gurgaon: independent floors, villas and plots for sale and rent, through Family&Flats."
                                        if not ads_ else None) or (f"{cnt('Independent floor', 'Sale')} independent floors for sale, {cnt('Independent floor', 'Rent')} for rent, {cnt('Plot')} plots and {cnt('Villa')} villas in Anant Raj Estate, Sector 63A, Golf Course Extension Road, Gurgaon."
                                        + (f" 3 BHK floors from \u20b9{min(f3):g} Cr." if f3 else "") + " Every enquiry handled by Family&Flats."))
    listed = P.get('inventory') == 'ads'
    lads, lads_v = [], 0   # 12 Dec 2026: a society with only our own flats (Emaar The Enclave) has no agent ads
    if listed:
        lads, lads_v = agent_ads(slug)
        n_s = sum(1 for a in lads if a['type'] == 'Sale'); n_r = len(lads) - n_s
        cr = [a['price'] for a in lads if a['type'] == 'Sale' and a.get('price')]
        rn = [a['price'] for a in lads if a['type'] == 'Lease' and a.get('price')]
        if lads:
            P = dict(P, glance=P.get('glance') or [["Developer", P['developer']], ["Homes", f"{bhk_text(P['bhk'])} {P.get('kind') or 'homes'}"],
                                                  ["Listed now", f"{n_s} for sale, {n_r} for rent"], ["Sector", f"{sector}, {road_name}"]],
                     desc=P.get('desc') or (f"{n_s} flats for sale & {n_r} for rent in {name}, Sector {sector} Gurgaon"
                                            + (f", from \u20b9{min(cr) / 1e7:.2f} Cr" if cr else "") + (f", rent from \u20b9{min(rn):,}/month" if rn else "")
                                            + ". Every enquiry handled by Family&Flats."))
    none_text = ("The developers have sold all homes here. We look for owners who resell a booking, and check what is paid, what is still due and the transfer charges. Tell us the BHK and budget." if P.get("resaleOnly") else "We share the developer's current price list and payment plan, and any bookings being resold (transfers), with what is still due. Tell us the BHK and budget." if uc else ("" if P.get("contacts") is False else f"We have contacts in {E(name)}. ") + "Tell us the BHK and budget, and we check current homes with owners, then send photos, floor and final price on WhatsApp before any visit.")
    none_text = E(P["saleNote"]) + " " + none_text if P.get("saleNote") else none_text  # what is sold out, 31 Dec 2026
    extra = price_faqs(slug, P)
    if extra:  # after the first question; the size answer replaces the short 'What homes are there'
        # 26 Dec 2026: "extraFaqs" in project-pages.json = checked answers for this society; "ownerAnswer" = its own answer for owners
        extra += [q for q in P.get('extraFaqs') or []]
        faqs = [[q, P['ownerAnswer']] if P.get('ownerAnswer') and q.startswith(('I own a', 'I booked a')) else [q, a] for q, a in faqs]
        if P.get('readyAnswer') and (faqs[0][0].endswith('ready to move?') or faqs[0][0].startswith('When is possession of')):  # 28 Dec 2026: a society where one tower is newer than the rest
            faqs[0] = [faqs[0][0], P['readyAnswer']]
        faqs = faqs[:1] + extra + [q for q in faqs[1:] if not (P.get('sizesText') and q[0].startswith('What homes are there'))]
    P = dict(P, lead=P.get('lead') or lead, about=P.get('about') or about, facts=P.get('facts') or facts, faqs=P.get('faqs') or faqs,
             pills=P.get('pills') or ([P['size'].split(',')[0]] if P.get('size') else []) + [bhk_text(P['bhk'])],
             amenities=P.get('amenities'))
    # Gold Standard switch (Arun, 14 Nov 2026): a project's photos show only after he approves the set
    # ("photosApproved": true in project-pages.json). Otherwise the page stays live with the fallback tiles.
    photos = [photo(slug, f, a) for f, a in P['photos']] if P.get('photosApproved') is True else []
    n = len(photos)
    big = photos[0] if photos else None
    t1, t2 = (photos[1] if n > 1 else None), (photos[2] if n > 2 else None)
    more = n - 3
    road_short = 'Golf Course Road' if 'Golf Course Road' in str(road_name) and 'Extension' not in str(road_name) else ('Golf Course Ext Road' if 'Extension' in str(road_name) else '')
    # 14 Dec 2026 (Arun "Yes Built", high-rent plan): rent searches come first ("ireo skyon rent" ranks on page 2)
    title = f'{name} Rent & Resale | Sector {sector}, {road_short}' if (not uc and road_short) else ''
    if title and len(title) > 66:
        title = f'{name} Rent & Resale | Sector {sector}, Gurgaon'
    if not title or len(title) > 66:
        title = f'{name} Sector {sector} Gurgaon | ' + ('New Booking & Resale' if uc else 'Resale & Rent Flats')
        if len(title) > 60:
            title = f'{name} Sector {sector} Gurgaon | Family&Flats'
        if len(title) > 60:
            title = f'{name} Sector {sector} | Family&Flats'
    desc = f"{name}, Sector {sector}, {road_name}, Gurgaon: {bhk_text(P['bhk'])} {P.get('kind') or ''}{', ' + stage[0].lower() if stage else ''}. Checked with owners, photos before you visit."
    desc = fit_desc(re.sub(r'\s+', ' ', P.get('desc') or desc))
    title = P.get('title') or title
    pills = ''.join([f'<li class="{stage[1]}">{E(stage[0])}</li>'] if stage else []) + ''.join(f'<li>{E(p)}</li>' for p in P['pills'] if p)
    near = nearby(slug, sector, road) if on_gce or P.get('nearby') else []
    crumb_mid = (f'<a href="/locations/golf-course-extension-road-gurugram/">Golf Course Extension Road</a><span aria-hidden="true">/</span><a href="/locations/golf-course-extension-road-gurugram/#sector-{sector.lower()}">Sector {E(sector)}</a>'
                 if on_gce else '<a href="/projects/">Projects</a>')
    near_html = near_block(name, near, P.get('nearbyTitle') or 'Nearby on Golf Course Extension Road')
    gallery = [{'src': p['src'], 'w': p['w'], 'h': p['h'], 'alt': p['alt']} for p in photos]
    og = SITE + (big['src'] if big else '/assets/main-logo.png')  # no approved photos: our logo, never another project's photo
    wa_text = f'Hi Family&Flats, I am looking for a flat in {name}, Sector {sector}.'
    from urllib.parse import quote
    cat = st or 'none'
    photo_btn = lambda i, p, big_: (f'<button type="button" class="vv-tile{" vv-tile-big" if big_ else ""}" data-i="{i}" aria-label="Open photo {i + 1} of {n}: {E(p["alt"])}">'
        + (f'<img src="{p["src"]}" srcset="{p["sm"]} 800w, {p["src"]} {p["w"]}w" sizes="(max-width:900px) 100vw, 680px" alt="{E(p["alt"])}" width="{p["w"]}" height="{p["h"]}" fetchpriority="high">' if big_
           else f'<img src="{p["sm"]}" alt="{E(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy">')
        + (f'<span class="vv-more">+{n - 3} photos</span>' if i == 2 and n > 3 else '') + '</button>')
    glance = P.get('glance') or [["Developer", P['developer']], ["Size", P.get('size') or "Ask us"], ["Homes", f"{bhk_text(P['bhk'])} {P.get('kind') or 'homes'}"], ["Sector", f"{sector}, {road_name}"]]
    tile_glance = (f'<div class="vv-tile vv-tile-big pjb-info pjb-info-big pjb-c-{cat}"><p class="pjb-info-k">At a glance</p>'
        f'<dl>{"".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in glance)}</dl>'
        f'<p class="pjb-info-n">{E(P.get("photoNote") or "Photos after our next visit")}</p></div>')
    when_v = P.get("possession") or "Ask us"
    if st != 'ready':
        when_v = "Possession: " + when_v
    tile_stage = (f'<div class="vv-tile pjb-info pjb-c-{cat}"><p class="pjb-info-k">{E(stage[0]) if stage else "Status"}</p>'
        f'<p class="pjb-info-v">{E(when_v if st else "Ask us for the current stage")}</p></div>')
    tile_wa = (f'<a class="vv-tile pjb-info pjb-info-wa" href="https://wa.me/{WA}?text={quote(wa_text)}" target="_blank" rel="noopener">'
        f'<p class="pjb-info-k"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i> Photos on WhatsApp</p>'
        f'<p class="pjb-info-v">Ask for current photos of a home</p></a>')
    slots = [photo_btn(0, big, True) if n else tile_glance]
    slots.append(photo_btn(1, t1, False) if n > 1 else tile_stage)
    slots.append(photo_btn(2, t2, False) if n > 2 else tile_wa)
    visual = f'<div class="vv-collage pjb-c-{cat}" role="group" aria-label="{E(name)} photos">' + ''.join(slots) + '</div>'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'isPartOf': {'@type': 'WebSite', 'name': 'Family&Flats', 'url': SITE + '/'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            ({'@type': 'ListItem', 'position': 2, 'name': 'Golf Course Extension Road', 'item': SITE + '/locations/golf-course-extension-road-gurugram/'} if on_gce else {'@type': 'ListItem', 'position': 2, 'name': 'Projects', 'item': SITE + '/projects/'}),
            {'@type': 'ListItem', 'position': 3, 'name': name, 'item': url}]},
        {'@type': 'ApartmentComplex', '@id': url + '#place', 'name': name, 'url': url, 'image': og,
         'address': {'@type': 'PostalAddress', 'streetAddress': f'Sector {sector}, {road_name}', 'addressLocality': 'Gurugram', 'addressRegion': 'Haryana', 'addressCountry': 'IN'}},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in P['faqs']]},
    ]}
    if are and are_ads()[0]:   # no broker ads (Arun 19 Dec) = the same box as every other society
        inv_block = ('      <div id="are-inventory" data-project="' + E(name) + '"></div>\n'
                     '      <p class="pjb-also">Listings come from agents\' current offers, read and checked by Family&amp;Flats. Price on request: ask us and we get the price. We confirm every property before your visit.</p>\n')
        are_v = are_ads()[1]
        extra_js = f'<script src="/assets/data/anant-raj-ads.js?v={are_v}"></script>\n<script src="/assets/js/ff-are-inventory.js?v={hashlib.md5(open(os.path.join(ROOT, 'assets/js/ff-are-inventory.js'), 'rb').read()).hexdigest()[:8]}"></script>\n'
    elif (listed and lads) or own_flats(slug):
        inv_block = ('      <div id="vv-inventory" data-slug="' + E(slug) + '" data-project="' + E(name) + '"></div>\n'
                     + ('      <p class="pjb-also">Listings come from agents\' current offers, read and checked by Family&amp;Flats. Agents appear by code only. Price on request: ask us and we get the price. We confirm every flat before your visit.</p>\n' if lads else
                        '      <p class="pjb-also">Flats checked by the Family&amp;Flats team. We confirm availability and price before your visit.</p>\n'))
        extra_js = (f'<script src="/assets/data/listings.js?v={file_v("assets/data/listings.js")}"></script>\n'
                    f'<script src="/assets/data/verified-listings.js?v={file_v("assets/data/verified-listings.js")}"></script>\n'
                    + (f'<script src="/assets/data/agent-ads-{slug}.js?v={lads_v}"></script>\n' if lads else '') +
                    f'<script src="/assets/js/ff-vv-inventory.js?v={inv_js_v()}"></script>\n')
    else:
        inv_block = f'''      <div class="pjb-none">
        <div><h3>No listings on our website right now</h3><p>{none_text}</p></div>
        <div class="pjb-none-cta"><a class="pjb-btn" href="#enquire" data-ask>Ask for current flats</a><a class="pjb-btn line" href="https://wa.me/{WA}?text={quote(wa_text)}" rel="noopener">WhatsApp us</a></div>
      </div>
'''
        extra_js = ''
    cards = verified_cards(slug)
    if cards:
        empty = '<div id="vv-inventory" data-slug="' + E(slug) + '" data-project="' + E(name) + '"></div>'
        if empty in inv_block:  # the inventory script replaces this content when it runs: no double cards for visitors
            inv_block = inv_block.replace(empty, empty[:-6] + '\n' + cards + '      </div>', 1)
        else:
            inv_block = cards + (inv_block if 'pjb-none' not in inv_block else '')
    cfg_opts = ''.join(f'<option>{E(b)}</option>' for b in P['bhk'])
    brochure = f'/projects/{slug}/images/{P["brochure"]}' if P.get('brochure') and os.path.exists(os.path.join(ROOT, f'projects/{slug}/images/{P["brochure"]}')) else ''
    return f'''﻿<!DOCTYPE html>
<html lang="en">
<head>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-FEF64E6YTW"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  if (!/(^|\\.)familyandflats\\.com$/.test(location.hostname)) window['ga-disable-G-FEF64E6YTW'] = true;  // count only the live site, not test copies
  gtag('js', new Date());

  gtag('config', 'G-FEF64E6YTW');
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">{ROBOTS(P)}
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/svg+xml" href="/assets/brand/ff-icon.svg"><link rel="apple-touch-icon" href="/assets/brand/ff-apple-touch-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.7.2/css/all.min.css">
<link rel="stylesheet" href="/assets/css/tokens.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/typography.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/layout.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/components.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/forms.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/header.css?v=phase3-batch8-redesign-b">
<link rel="stylesheet" href="/assets/css/footer.css?v=t0195">
<link rel="stylesheet" href="/assets/css/responsive.css?v=phase3-batch8-redesign">
<link rel="stylesheet" href="/assets/css/project-detail.css?v=phase3-batch8-redesign-2">
<link rel="stylesheet" href="/assets/css/listings.css?v=phase3-all-projects">
<link rel="stylesheet" href="/assets/css/ff-vv-inventory.css?v=por1">
<link rel="stylesheet" href="/assets/css/ff-vv-listings-b.css?v=2">
<link rel="stylesheet" href="/assets/css/ff-vv-lower-b.css?v=2">
<link rel="stylesheet" href="/assets/css/ff-vv-collage.css?v=1">
<link rel="stylesheet" href="/assets/css/ff-vv-hero-b.css?v=1">
<link rel="stylesheet" href="/assets/css/ff-project-b.css?v={V}">
{VV_STYLES}
{f'<link rel="preload" as="image" href="{big["src"]}" imagesrcset="{big["sm"]} 800w, {big["src"]} {big["w"]}w" imagesizes="(max-width:900px) 100vw, 680px">' if big else ''}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Family&amp;Flats">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body data-project="{E(slug)}">
<!-- Generated by scripts/generate-project-pages.py from scripts/project-pages.json; do not edit by hand. -->
<div id="header-placeholder"></div>

  <main id="main-content">
  <section class="vvb-hero" aria-labelledby="vvb-title">
    <div class="vvb-inner">
      <div class="vvb-copy">
        <nav class="vvb-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span>{crumb_mid}<span aria-hidden="true">/</span><span aria-current="page">{E(name)}</span></nav>
        <h1 id="vvb-title">{E(name)}, Sector {E(sector)}</h1>
        <p class="vvb-lead">{E(P['lead'])}</p>
        <ul class="vvb-pills">{pills}</ul>
      </div>
      <div class="vvb-visual">
        {visual}
      </div>
    </div>
    <form class="vvb-search pjb-ask" id="pjb-ask" aria-label="Ask for current flats in {E(name)}">
      <div class="vvb-seg" role="group" aria-label="Buy or rent">
        <button type="button" class="on" data-type="BUY" aria-pressed="true">Buy</button>
        {'' if uc else '<button type="button" data-type="LEASE" aria-pressed="false">Rent</button>'}
      </div>
      <label class="vvb-field" for="pjb-bhk">Home type
        <select id="pjb-bhk"><option value="">Any home</option>{cfg_opts}</select>
      </label>
      <button type="submit" class="vvb-go">Ask for current flats</button>
    </form>
  </section>

  <section id="Ready-to-move" class="section">
    <div class="wrap">
      <div class="vvl-head">
        <h2>Homes available now</h2>
        <p>Flats visited and checked by our team. Don&#39;t see your flat here? Tell us what you need. We check with owners and other agents on your behalf, and come back with homes that fit.</p>
      </div>
{inv_block}      <p class="pjb-also">Ready to look elsewhere too? <a href="/sale.html">Homes for sale in Gurugram</a> · <a href="/lease.html">Homes for rent in Gurugram</a></p>
    </div>
  </section>

  <section class="vvx-section vvx-about" id="about" aria-labelledby="about-title">
    <div class="vvx-wrap vvx-about-grid">
      <div class="vvx-about-text">
        <h2 id="about-title">About {E(name)}</h2>
        <p>{E(P['about'])}</p>
        <dl class="vvx-facts">
          {''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in P['facts'])}
        </dl>
      </div>
      <div class="vvx-amenities">
        <h3>{('What is planned' if uc else 'Amenities') if P['amenities'] else 'How Family&amp;Flats helps'}</h3>
        <ul>
          {''.join(f'<li><i class="fa-solid {E(i)}" aria-hidden="true"></i><div><b>{E(t)}</b><span>{E(d)}</span></div></li>' for i, t, d in (P['amenities'] or HELP))}
        </ul>
      </div>
    </div>
  </section>

{near_html}

<section class="section" id="enquire">
    <div class="wrap">
      <div class="vv-contact-panel">
        <div class="vv-contact-copy">
          <h2>Photos and final price on WhatsApp, before you visit</h2>
          <p>
            Share your requirement and the Family&amp;Flats team will check real options, floor, view, size, price context and visit feasibility. Every enquiry comes to us, so you deal with one team throughout.
          </p>
          <p class="vvx-links">{f'<a href="{brochure}" download>Download brochure (PDF)</a> · ' if brochure else ''}<a href="tel:+919319305800">Call +91 93193 05800</a></p>
          <ol class="vv-steps">
            <li><b>We check the flat</b><span>Availability, price and floor confirmed with the owner or agent, usually the same day.</span></li>
            <li><b>Photos and video on WhatsApp</b><span>See the actual flat before you spend time on a visit.</span></li>
            <li><b>Visit and negotiation</b><span>One Family&amp;Flats advisor arranges the visit and supports you to closing.</span></li>
          </ol>
        </div>

        <form id="vv-enquiry" class="vv-form-card" data-ff-enquiry="off" data-project="{E(name)}" novalidate>
          <h3 class="vv-form-title">Tell us what you are looking for</h3>
          <p class="vv-form-sub">Your requirement reaches the Family&amp;Flats team for follow-up.</p>
          <div class="vv-ref" id="vv-ref" hidden>
            <span>Enquiring about <b id="vv-ref-id"></b><span id="vv-ref-kind"></span></span>
            <button type="button" id="vv-ref-remove">Remove</button>
          </div>
          <div class="vv-form-grid">
            <div><label for="vv-name">Name *</label><input id="vv-name" name="name" type="text" autocomplete="name"></div>
            <div><label for="vv-phone">Mobile *</label><input id="vv-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel"></div>
            <div><label for="vv-looking">Looking to</label><select id="vv-looking" name="transactionType"><option value="BUY">Buy</option>{'' if uc else '<option value="LEASE">Rent</option>'}</select></div>
            <div><label for="vv-config">Configuration</label><select id="vv-config" name="configuration"><option value="">Any configuration</option>{cfg_opts}</select></div>
            <div class="vv-full"><label for="vv-note">Anything specific?</label><textarea id="vv-note" name="message" rows="3" placeholder="Floor, furnishing, view, visit timing"></textarea></div>
            <label class="vv-full vv-consent"><input type="checkbox" id="vv-consent" name="consent"> I agree to be contacted by Family&amp;Flats about my requirement.</label>
            <input class="vv-hp" name="company" tabindex="-1" autocomplete="off" aria-hidden="true" aria-label="Company">
            <p class="vv-full vv-err" id="vv-err" role="alert"></p>
            <button type="submit" class="vv-full" id="vv-send">Send requirement</button>
          </div>
        </form>
      </div>
    </div>
  </section>

  <section class="section white vvx-faq" id="faq">
    <div class="wrap">
      <div class="vvx-head">
        <h2>Questions buyers ask</h2>
      </div>
      <div class="vv-faq">
{''.join(f"""        <article>
          <h3>{E(q)}</h3>
          <p>{E(a)}</p>
        </article>
""" for q, a in P['faqs'])}      </div>
    </div>
  </section>

  <section class="vvx-rera" aria-label="Agent registration">
    <div class="vvx-wrap"><p><b>Family&amp;Flats</b> · HARERA Gurugram registered real estate agent · RC/HARERA/GGM/1766/1361/2022/134 · <a href="/projects/ireovictoryvalley/images/Agent-rera.jpeg" target="_blank" rel="noopener">View certificate</a> · Not the developer's official website.</p></div>
  </section>
  </main>

<div id="footer-placeholder"></div>
<script>window.FF_GALLERY = {json.dumps(gallery, ensure_ascii=False)};</script>
<script src="/assets/js/main.js?v=track-20261219"></script>
<script src="/assets/js/ff-vv-enquiry.js?v={V}"></script>
<script src="/assets/js/ff-vv-gallery.js?v={V}"></script>
<script src="/assets/js/ff-vv-faq.js?v=1"></script>
{extra_js}<script src="/assets/js/ff-project-b.js?v={V}"></script>
</body>
</html>
'''


def ROBOTS(P):
    """22 Dec 2026 (policy 3a): a society page with checked facts but no real photos, no live flat and no price data
    stays off Google ("noindex": true in project-pages.json) until it earns it. Remove the flag when photos arrive."""
    return '\n<meta name="robots" content="noindex,follow">' if P.get('noindex') else ''


def keep_shell(new, old):
    for k in ('header', 'footer'):
        m = re.search(r'<div id="%s-placeholder"[^>]*>.*?</div><!--/ff-%s-->' % (k, k), old, re.S)
        if m:
            new = new.replace(f'<div id="{k}-placeholder"></div>', m.group(0), 1)
    # 22 Dec 2026: keep blocks other scripts add to the page, so re-running this never wipes them:
    # the rent & price section (society-price-section.py, from private ad data that is not in the repo),
    # and the 'Flats by size' row and our own answers (generate-area-pages.py).
    m = re.search(r'  <!-- ff-prices:start.*?<!-- ff-prices:end -->\r?\n', old, re.S)
    anchor = '  <section class="section pjb-near" id="nearby"'
    if anchor not in new:  # societies off the Extension road have no 'Nearby' block (The Corridors)
        anchor = '<section class="section" id="enquire">'
    if m and 'ff-prices:start' not in new and anchor in new:
        new = new.replace(anchor, m.group(0).replace('\r\n', '\n') + '\n' + anchor, 1)
    for S, END, before in (('<!-- ff-bhk-links:start', '<!-- ff-bhk-links:end -->', '<section class="section white vvx-faq" id="faq">'),):
        m = re.search(re.escape(S) + r'.*?' + re.escape(END) + r'\r?\n?', old, re.S)
        if m and S not in new and before in new:
            new = new.replace(before, m.group(0).replace('\r\n', '\n') + ('  ' if before.startswith('<!--') else '') + before, 1)
    # 28 Dec 2026: the answers of generate-area-pages.py stand inside the question list, after the first question
    m = re.search(r'[ ]*<!-- ff-quick-answers:start.*?<!-- ff-quick-answers:end -->\r?\n', old, re.S)
    first = re.search(r'<div class="vv-faq">\s*<article>.*?</article>\n', new, re.S)
    if m and first and 'ff-quick-answers:start' not in new:
        new = new[:first.end()] + m.group(0).replace('\r\n', '\n') + new[first.end():]
    # 24 Dec 2026: rent strip and owner form (society-lead-blocks.py) with their css and js
    o = old.replace('\r\n', '\n')
    for S, END, befores in (('<!-- ff-rent-strip:start -->', '<!-- ff-rent-strip:end -->\n', ['  <section id="Ready-to-move" class="section">']),
                            ('<!-- ff-owner:start -->', '<!-- ff-owner:end -->\n\n', ['  <section class="section pjb-near" id="nearby"', '<section class="section" id="enquire">'])):
        m = re.search(re.escape(S) + r'.*?' + re.escape(END), o, re.S)
        for before in befores:
            if m and S not in new and before in new:
                new = new.replace(before, m.group(0) + before, 1)
    for pat, before in ((r'<link rel="stylesheet" href="/assets/css/ff-society-leads\.css[^>]*>\n', '<meta property="og:type"'),
                        (r'<script src="/assets/js/ff-society-leads\.js[^>]*></script>\n', '</body>')):
        m = re.search(pat, o)
        if m and m.group(0) not in new:
            new = new.replace(before, m.group(0) + before, 1)
    return new


road = road_projects()
stale = 0
for slug, P in data.items():
    if only and slug not in only:
        continue
    target = os.path.join(OUT or ROOT, 'projects', slug, 'index.html')
    live = os.path.join(ROOT, 'projects', slug, 'index.html')
    old = open(live, encoding='utf-8', newline='').read() if os.path.exists(live) else ''
    new = page(slug, P, road)
    if 'Generated by scripts/generate-project-pages.py' in old:
        new = keep_shell(new, old)
    new = new.replace('\r\n', '\n').replace('\n', '\r\n')
    if CHECK:
        if new != old:
            stale += 1; print('STALE', slug)
        continue
    os.makedirs(os.path.dirname(target), exist_ok=True)
    if not OUT and os.path.exists(live) and 'Generated by scripts/generate-project-pages.py' not in old:
        bk = os.path.join(ROOT, 'projects', slug, '_backup_before_design_b', 'index.html')  # _backup* is never deployed
        os.makedirs(os.path.dirname(bk), exist_ok=True)
        if not os.path.exists(bk):
            open(bk, 'w', encoding='utf-8', newline='').write(old)
    open(target, 'w', encoding='utf-8', newline='').write(new)
    print('WROTE', os.path.relpath(target, OUT or ROOT))
if not only or 'ireo-victory-valley' in only:
    stale += vv_nearby(road) and CHECK
print(f'PROJECT_PAGES_{"CHECK" if CHECK else "DONE"} stale={stale}')
if CHECK and stale:
    sys.exit(1)
