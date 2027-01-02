#!/usr/bin/env python3
"""Family&Flats brochures (PDF, 2 pages, 3 with own photos) of every project page, from scripts/project-pages.json
and the price table of the page itself. 28 Dec 2026: the PDFs of 24 Dec kept old RERA numbers and dates, because nothing
rebuilt them. Run after every change of possession, rera, size, sizesText or prices:
    python3 scripts/generate-brochures.py            builds the ones whose facts changed
    python3 scripts/generate-brochures.py --all      builds every one again (after a change of the design)
    python3 scripts/generate-brochures.py --check    only names the ones that are out of date (needs pdftotext)
Needs playwright with chromium, pillow. Photos: only our own approved ones (file name starts with ff-), never a developer image.
Order for a new project: brochure first, then generate-project-pages.py, because the page shows the link only if the file exists.
Victory Valley has a page made by hand, so its facts stand here (VV)."""
import base64, html, io, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
LOGO = os.path.join(ROOT, 'scripts', 'brochure-logo.png')
STAGE = {'ready': 'Ready to move.', 'under-construction': 'Under construction.', 'new-launch': 'New launch.'}
VV = {'name': 'IREO Victory Valley', 'sector': '67', 'developer': 'IREO', 'stage': 'ready', 'possession': 'Completed', 'bhk': ['2 BHK', '3 BHK', '4 BHK', 'Penthouse'],
      'kind': 'apartments', 'size': 'About 25 acres, 750+ homes', 'imgdir': 'ireovictoryvalley', 'brochure': 'IREO-Victory-Valley-Family-and-Flats.pdf',
      'sizesText': '2, 3 and 4 BHK flats and penthouses. Some 3 and 4 BHK layouts include a servant room, study or duplex level.',
      'photos': [['ff-vv-ov-06.jpg', 'Clubhouse and pool from above'], ['ff-vv-ov-01-sm.jpg', 'Swimming pool with towers and clubhouse'], ['ff-vv-ov-04-sm.jpg', 'The pool and paths at night']],
      'amenities': [['', 'Pool and clubhouse', 'Resort-style pool, clubhouse and recreation zones.'], ['', 'Fitness and sports', 'Fitness centre and sports facilities for residents.'],
                    ['', 'Central greens', 'Landscaped gardens, open lawns and walking paths.'], ['', 'Gated and secure', 'Controlled entry and round-the-clock security.']]}


def table(slug):
    t = open(os.path.join(ROOT, 'projects', slug, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', t, re.S)
    out = []
    for h in ('Monthly rent', 'Asking price to buy'):
        s = re.search(h + r'</h3>.*?</table>', m[0], re.S) if m else None
        rows = [[re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', c))).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
                for r in re.findall(r'<tr[^>]*>\s*(<td.*?)</tr>', s[0], re.S)] if s else []
        out.append([r for r in rows if len(r) > 2 and ('\u20b9' in r[1] or r[1] == 'Ask us' and 'sq ft' in r[0])])
    when = (re.search(r'read between (.+?)\. ', m[0]) or ['', ''])[1] if m else ''
    newer = re.search(r'The figures for [^.]+ are newer: \d+ broker ads of ([^.]+)\.', m[0]) if m else None
    return out[0], out[1], when + (f'; some newer, from {newer[1]}' if newer else '')


def facts(P):
    b = P['bhk']
    if len(b) > 1 and all(re.fullmatch(r'\d(\.5)? BHK', x) for x in b):
        b = [x.replace(' BHK', '') for x in b]
        homes = ', '.join(b[:-1]) + ' and ' + b[-1] + ' BHK '
    else:
        homes = (', '.join(b[:-1]) + ' and ' + b[-1] if len(b) > 1 else b[0]) + ' '
    if b[-1] == 'Penthouse':
        homes = ', '.join(x.replace(' BHK', '') for x in b[:-2]) + ' and ' + b[-2] + ' flats and penthouses'
    kind = P.get('kind', 'apartments')
    homes = homes.strip() if re.search('floor|Villa|penthouses', homes) else homes + kind
    f = [('Developer', P.get('developer') or 'Ask us'), ('Homes', homes), ('Size', P.get('size') or 'Ask us')]
    v = P.get('possession') or 'Ask us'
    if P['stage'] == 'ready':
        v = f'Completed in {v}' if re.fullmatch(r'\d{4}', v) else 'Ready to move s' + v[1:] if v.startswith('Since') else 'Ready to move since a' + v[1:] if v.startswith('About') else v
    f.append(('Status', 'Completed, ready to move' if v == 'Completed' else v) if P['stage'] == 'ready' else ('Possession', v))
    if P.get('rera'):
        f.append(('RERA no.', P['rera']))
    elif P['stage'] != 'ready':
        f.append(('RERA no.', 'Ask us: we check it on HARERA'))
    return f


def photo(slug, P, n, w):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(os.path.join(ROOT, 'projects', P.get('imgdir') or slug, 'images', n))).convert('RGB')
    im.thumbnail((w, w * 2))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=82)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def rows_html(head, rows):
    return '<table><tr>' + ''.join(f'<th>{h}' for h in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{"<b>" if i == 1 else ""}{E(c)}{"</b>" if i == 1 else ""}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</table>'


def doc(slug, P):
    rent, sale, when = table(slug)
    ready = P['stage'] == 'ready'
    road = P.get('road') or 'Golf Course Extension Road'
    logo = 'data:image/png;base64,' + base64.b64encode(open(LOGO, 'rb').read()).decode()
    own = [p for p in P.get('photos') or [] if p[0].startswith('ff-') and os.path.exists(os.path.join(ROOT, 'projects', P.get('imgdir') or slug, 'images', p[0]))]
    top = f'<div class="hero"><img src="{photo(slug, P, own[0][0], 1500)}" alt=""></div>' if own else f'<div class="top"><img src="{logo}" alt=""></div>'
    rest = own[1:7] if len(own) > 6 else own[1:5] if len(own) > 4 else own[1:4]
    look = (f'<div class="p p2"><div class="in"><h2>A look around</h2><p>Real photos from Family&amp;Flats files.</p><div class="g {"two" if len(rest) > 3 else "one"} n{len(rest)}">'
            + ''.join(f'<figure><img src="{photo(slug, P, a, 1000)}" alt=""><figcaption>{E(b)}</figcaption></figure>' for a, b in rest) + '</div></div></div>') if rest else ''
    f = ''.join(f'<div><small>{E(a)}</small><b>{E(b)}</b></div>' for a, b in facts(P))
    if rent or sale:
        price = f'<p>Asking figures from broker ads read between {E(when)}. Final figures depend on floor, view, furnishing and negotiation.</p>'
        if rent:
            price += '<h3>Monthly rent</h3>' + rows_html(('Home', 'Typical rent', 'Most ads', 'Typical size'), rent)
        if sale:
            price += '<h3>Asking price to buy</h3>' + rows_html(('Home', 'Typical price', 'Most ads', 'Per sq ft', 'Typical size'), sale)
    elif ready:
        price = '<p>We do not print a figure without enough recent ads. Tell us the size you want and we check today\'s rent or asking price with the owner.</p>'
    elif P.get('resaleOnly'):
        price = '<p>The developers have sold all homes here. We find owners who resell a booking and share the asking price on WhatsApp.</p>'
    else:
        price = '<p>We share the current price and payment plan for the home you want on WhatsApp, from the developer or from an owner reselling a booking.</p>'
    price = f'<p><b>{E(P["saleNote"])}</b></p>' + price if P.get('saleNote') else price
    ask = ('Looking for a home, or own one here?', 'Tell us your size and budget. We check with the owner and send photos before you visit.') if ready else ('Looking for a home, or booked one here?', 'Tell us your size and budget. We check the current price, payment plan and possession date before you book.')
    am = ''.join(f'<div><b>{E(a[1])}</b><span>{E(a[2].replace('in the facts beside this box', 'on the first page'))}</span></div>' for a in P.get('amenities') or [])
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{E(P["name"])} brochure, Family&amp;Flats</title><style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:"Liberation Sans",Arial,sans-serif;color:#0b1a33;font-size:12.5px;line-height:1.55;-webkit-print-color-adjust:exact}}
.p{{width:210mm;height:296.8mm;position:relative;page-break-after:always;overflow:hidden}}.p:last-child{{page-break-after:auto}}
.top{{height:67.5mm;border-bottom:2.5px solid #15803d;text-align:center;padding-top:5mm}}.top img{{height:58mm}}
.hero img{{display:block;width:100%;height:158mm;object-fit:cover}}.g{{display:grid;gap:5mm;margin-top:5mm}}.two{{grid-template-columns:1fr 1fr}}.g figure{{margin:0}}.g img{{display:block;width:100%;height:65mm;object-fit:cover;border-radius:4px}}.g.n4 img{{height:98mm}}.g.n1 img,.g.n2 img{{height:112mm}}.g.n3.one img{{height:70mm}}.g figcaption{{font-size:11.5px;color:#41506a;margin-top:3px}}
.in{{padding:0 15mm}}h1{{font-size:39px;line-height:1.15;margin-top:7mm;letter-spacing:-.5px}}.sub{{font-size:15px;margin-top:4px}}.sub b{{color:#15803d}}
.f{{display:grid;grid-template-columns:1fr 1fr;column-gap:10mm;margin-top:7mm}}.f div{{border-top:1px solid #d5dbe5;padding:6px 0 9px}}.f small{{display:block;color:#5b6b85;font-size:10.5px}}.f b{{font-size:14px;line-height:1.35;display:block}}
.s{{margin-top:7mm;font-size:13.5px}}.p2{{padding-top:15mm}}h2{{font-size:22px;margin-bottom:6px}}.p2 p{{font-size:13.5px}}h3{{font-size:16px;margin:16px 0 6px}}
table{{width:100%;border-collapse:collapse}}th{{text-align:left;font-size:10.5px;color:#5b6b85;padding:6px 5px}}td{{padding:6px 5px;font-size:13px}}th,td{{border-bottom:1px solid #d5dbe5}}
.a{{display:grid;grid-template-columns:1fr 1fr;gap:12px 14mm}}.a b{{display:block;font-size:13.5px}}.a span{{color:#41506a;font-size:12px}}
.c{{background:#123d29;color:#fff;border-radius:6px;padding:24px;margin-top:26px}}.c h2{{font-size:21px}}.c .n{{font-size:21px;font-weight:700;margin:4px 0}}
.x{{position:absolute;left:15mm;right:15mm;bottom:10mm;color:#5b6b85;font-size:11px}}</style></head><body>
<div class="p">{top}<div class="in"><h1>{E(P["name"])}</h1><p class="sub">Sector {E(P["sector"])}, {E(road)}, Gurgaon. <b>{STAGE[P["stage"]]}</b></p>
<div class="f">{f}</div>{f'<p class="s"><b>Sizes.</b> {E(P["sizesText"])}</p>' if P.get("sizesText") else ''}</div></div>
{look}<div class="p p2"><div class="in"><h2>{"Rent and prices" if ready else "Prices"}</h2>{price}<h3>{"Inside the society" if ready else "What is planned"}</h3><div class="a">{am}</div>
<div class="c"><h2>{ask[0]}</h2><p>{ask[1]}</p><p class="n">Call or WhatsApp +91 93193 05800</p><p>familyandflats.com/projects/{slug}</p></div></div>
<p class="x">Family&amp;Flats, Gurgaon. HARERA registered agent: RC/HARERA/GGM/1766/1361/2022/134. This is not the developer's official brochure. Facts are from public listings and the Haryana RERA list; we confirm them before any visit. December 2026.</p></div></body></html>'''


def main():
    D = json.load(open(os.path.join(ROOT, 'scripts', 'project-pages.json'), encoding='utf-8'))['projects']
    n = lambda s: re.sub(r'\s+', '', s)
    old = []
    for slug, P in list(D.items()) + [('ireo-victory-valley', VV)]:
        if P.get('stage') not in STAGE or not P.get('brochure'):
            continue
        f = os.path.join(ROOT, 'projects', P.get('imgdir') or slug, 'images', P['brochure'])
        t = n(subprocess.run(['pdftotext', '-raw', f, '-'], capture_output=True, text=True).stdout) if os.path.exists(f) else ''
        want = [b for _, b in facts(P)] + [P.get('sizesText') or ''] + [r[1] for k in table(slug)[:2] for r in k]
        if '--all' in sys.argv or not all(n(w) in t for w in want):
            old.append((slug, P, f))
    print('BROCHURES out of date:', len(old), ' '.join(s for s, _, _ in old))
    if '--check' in sys.argv:
        return sys.exit(1 if old else 0)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for slug, P, f in old:
            os.makedirs(os.path.dirname(f), exist_ok=True)
            g = b.new_page(); g.set_content(doc(slug, P)); g.pdf(path=f, prefer_css_page_size=True, print_background=True); g.close()
            print('WROTE', os.path.relpath(f, ROOT))
        b.close()


main()
