#!/usr/bin/env python3
"""Family&Flats brochures (2-page PDF) of the under-construction and new-launch projects, from scripts/project-pages.json
and the price table of the page itself. 28 Dec 2026: the PDFs of 24 Dec kept old RERA numbers and dates, because nothing
rebuilt them. Run after every change of possession, rera, size, sizesText or prices:
    python3 scripts/generate-brochures.py            builds the ones whose facts changed
    python3 scripts/generate-brochures.py --all      builds every one again (after a change of the design)
    python3 scripts/generate-brochures.py --check    only names the ones that are out of date (needs pdftotext)
Needs playwright with chromium. Ready-to-move brochures (with photos) are not made here."""
import base64, html, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
LOGO = os.path.join(ROOT, 'scripts', 'brochure-logo.png')
STAGE = {'under-construction': 'Under construction.', 'new-launch': 'New launch.'}


def table(slug):
    t = open(os.path.join(ROOT, 'projects', slug, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', t, re.S)
    s = re.search(r'Asking price to buy</h3>.*?</table>', m[0], re.S) if m else None
    rows = [[html.unescape(re.sub('<[^>]+>', '', c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            for r in re.findall(r'<tr>(<td.*?)</tr>', s[0], re.S)] if s else []
    when = (re.search(r'read between (.+?)\. ', m[0]) or ['', ''])[1] if m else ''
    return [r for r in rows if '\u20b9' in r[1]], when


def facts(P):
    b = [x.replace(' BHK', '') for x in P['bhk']]
    homes = (', '.join(b[:-1]) + ' and ' + b[-1] if len(b) > 1 else b[0]) + ' BHK ' + P.get('kind', 'apartments')
    return [('Developer', P['developer']), ('Homes', homes), ('Size', P.get('size') or 'Ask us'),
            ('Possession', P.get('possession') or 'Ask us'), ('RERA no.', P.get('rera') or 'Ask us: we check it on HARERA')]


def doc(slug, P):
    rows, when = table(slug)
    road = P.get('road') or 'Golf Course Extension Road'
    logo = 'data:image/png;base64,' + base64.b64encode(open(LOGO, 'rb').read()).decode()
    f = ''.join(f'<div><small>{E(a)}</small><b>{E(b)}</b></div>' for a, b in facts(P))
    if rows:
        price = (f'<p>Asking figures from broker ads read between {E(when)}. Final figures depend on floor, view, furnishing and negotiation.</p>'
                 '<h3>Asking price to buy</h3><table><tr><th>Home<th>Typical price<th>Most ads<th>Per sq ft<th>Typical size</tr>'
                 + ''.join('<tr>' + ''.join(f'<td>{"<b>" if i == 1 else ""}{E(c)}{"</b>" if i == 1 else ""}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows) + '</table>')
    else:
        price = '<p>We share the current price and payment plan for the home you want on WhatsApp, from the developer or from an owner reselling a booking.</p>'
    am = ''.join(f'<div><b>{E(a[1])}</b><span>{E(a[2])}</span></div>' for a in P.get('amenities') or [])
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{E(P["name"])} brochure, Family&amp;Flats</title><style>
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:"Liberation Sans",Arial,sans-serif;color:#0b1a33;font-size:12.5px;line-height:1.55;-webkit-print-color-adjust:exact}}
.p{{width:210mm;height:296.8mm;position:relative;page-break-after:always;overflow:hidden}}.p:last-child{{page-break-after:auto}}
.top{{height:67.5mm;border-bottom:2.5px solid #15803d;text-align:center;padding-top:5mm}}.top img{{height:58mm}}
.in{{padding:0 15mm}}h1{{font-size:39px;line-height:1.15;margin-top:7mm;letter-spacing:-.5px}}.sub{{font-size:15px;margin-top:4px}}.sub b{{color:#15803d}}
.f{{display:grid;grid-template-columns:1fr 1fr;column-gap:10mm;margin-top:7mm}}.f div{{border-top:1px solid #d5dbe5;padding:6px 0 9px}}.f small{{display:block;color:#5b6b85;font-size:10.5px}}.f b{{font-size:14px;line-height:1.35;display:block}}
.s{{margin-top:7mm;font-size:13.5px}}.p2{{padding-top:15mm}}h2{{font-size:22px;margin-bottom:6px}}.p2 p{{font-size:13.5px}}h3{{font-size:16px;margin:16px 0 6px}}
table{{width:100%;border-collapse:collapse}}th{{text-align:left;font-size:10.5px;color:#5b6b85;padding:6px 5px}}td{{padding:6px 5px;font-size:13px}}th,td{{border-bottom:1px solid #d5dbe5}}
.a{{display:grid;grid-template-columns:1fr 1fr;gap:12px 14mm}}.a b{{display:block;font-size:13.5px}}.a span{{color:#41506a;font-size:12px}}
.c{{background:#123d29;color:#fff;border-radius:6px;padding:24px;margin-top:26px}}.c h2{{font-size:21px}}.c .n{{font-size:21px;font-weight:700;margin:4px 0}}
.x{{position:absolute;left:15mm;right:15mm;bottom:10mm;color:#5b6b85;font-size:11px}}</style></head><body>
<div class="p"><div class="top"><img src="{logo}" alt=""></div><div class="in"><h1>{E(P["name"])}</h1><p class="sub">Sector {E(P["sector"])}, {E(road)}, Gurgaon. <b>{STAGE[P["stage"]]}</b></p>
<div class="f">{f}</div>{f'<p class="s"><b>Sizes.</b> {E(P["sizesText"])}</p>' if P.get("sizesText") else ''}</div></div>
<div class="p p2"><div class="in"><h2>Prices</h2>{price}<h3>What is planned</h3><div class="a">{am}</div>
<div class="c"><h2>Looking for a home, or booked one here?</h2><p>Tell us your size and budget. We check the current price, payment plan and possession date before you book.</p><p class="n">Call or WhatsApp +91 93193 05800</p><p>familyandflats.com/projects/{slug}</p></div></div>
<p class="x">Family&amp;Flats, Gurgaon. HARERA registered agent: RC/HARERA/GGM/1766/1361/2022/134. This is not the developer's official brochure. Facts are from public listings and the Haryana RERA list; we confirm them before any visit. December 2026.</p></div></body></html>'''


def main():
    D = json.load(open(os.path.join(ROOT, 'scripts', 'project-pages.json'), encoding='utf-8'))['projects']
    n = lambda s: re.sub(r'\s+', '', s)
    old = []
    for slug, P in D.items():
        f = os.path.join(ROOT, 'projects', slug, 'images', P.get('brochure') or '-')
        if P.get('stage') not in STAGE or not os.path.exists(f):
            continue
        t = n(subprocess.run(['pdftotext', '-raw', f, '-'], capture_output=True, text=True).stdout)
        want = [b for _, b in facts(P)] + [P.get('sizesText') or ''] + [r[1] for r in table(slug)[0]]
        if '--all' in sys.argv or not all(n(w) in t for w in want):
            old.append((slug, P, f))
    print('BROCHURES out of date:', len(old), ' '.join(s for s, _, _ in old))
    if '--check' in sys.argv:
        return sys.exit(1 if old else 0)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for slug, P, f in old:
            g = b.new_page(); g.set_content(doc(slug, P)); g.pdf(path=f, prefer_css_page_size=True, print_background=True); g.close()
            print('WROTE', os.path.relpath(f, ROOT))
        b.close()


main()
