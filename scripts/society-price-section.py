#!/usr/bin/env python3
"""Add a 'Rent and prices' section to one society's project page (Arun 22 Dec 2026: one strong page per society,
premium, no thin pages). Reads a PRIVATE list of broker ads (JSON: type Lease/Sale, bhk, price, size, d=YYYY-MM-DD)
that is never committed; only medians and ranges are published. No broker, flat number, tower or floor is shown.

Usage: python3 scripts/society-price-section.py <project-dir> "<Society name>" <ads.json>
The section is written between <!-- ff-prices:start --> and <!-- ff-prices:end -->, after the About section.
"""
import datetime
import html
import json
import re
import statistics as st
import sys

E = html.escape
MIN_ADS = 5


def fm(v, kind):
    if kind == 'Lease':
        return (f'₹{v / 1e5:.2f}'.rstrip('0').rstrip('.') + ' L') if v >= 1e5 else f'₹{round(v / 1e3)}k'
    return f'₹{v / 1e7:.2f}'.rstrip('0').rstrip('.') + ' Cr'


def dt(d):
    if len(d) == 7:  # month only (the app's saved ads, 24 Dec 2026)
        return datetime.date.fromisoformat(d + '-01').strftime('%B %Y')
    x = datetime.date.fromisoformat(d)
    return f'{x.day} {x.strftime("%B %Y")}'


def mid(vals):
    v = sorted(vals)
    return st.median(v), v[int(len(v) * 0.2)], v[min(len(v) - 1, int(len(v) * 0.8))]


def build(name, ads, home=''):
    """home: 'villa' or 'floor' where the society has no flats. Size columns are left out when no ad gives a size."""
    sized = any(a.get('size') for a in ads)
    first, latest = min(a['d'] for a in ads), max(a['d'] for a in ads)
    rows, faqs, n_ads = {'Lease': [], 'Sale': []}, [], {'Lease': 0, 'Sale': 0}
    for kind in ('Lease', 'Sale'):
        for n in sorted({a['bhk'] for a in ads if a['type'] == kind}):
            g = [a for a in ads if a['type'] == kind and a['bhk'] == n]
            if len(g) < MIN_ADS:
                continue
            med, lo, hi = mid([a['price'] for a in g])
            sizes = sorted(a['size'] for a in g if a.get('size'))
            label = f'{n} BHK {home}'.strip()
            size = f'{round(st.median(sizes), -1):,.0f} sq ft' if sizes else '–'
            cells = [label, f'<b>{fm(med, kind)}</b>' + ('<small>/month</small>' if kind == 'Lease' else ''), (f'{fm(lo, kind)} – {fm(hi, kind)}' if kind == 'Lease' else f'{fm(lo, kind)[:-3]}–{fm(hi, kind)[1:]}'), size]
            if kind == 'Sale':
                psf = [a['price'] / a['size'] for a in g if a.get('size')]
                cells.insert(3, f'₹{round(st.median(psf), -2):,.0f}' if psf else '–')
            if not sized:
                cells = cells[:3]
            rows[kind].append('<tr>' + ''.join(f'<td class="sz">{c}</td>' if sized and i == len(cells) - 1 else f'<td>{c}</td>' for i, c in enumerate(cells)) + '</tr>')
            n_ads[kind] += len(g)
            word, per = ('rent', ' a month') if kind == 'Lease' else ('asking price', '')
            faqs.append((f'What is the {word} of a {label} in {name}?',
                         f'Typically about {fm(med, kind)}{per}; most ads ask {fm(lo, kind)} to {fm(hi, kind)} '
                         f'({len(g)} ads, {dt(first)} to {dt(latest)}). Final figures depend on floor, view, furnishing and negotiation.'))
    css = ('<style>.ffpr{padding:clamp(36px,6vw,64px) 0}.ffpr .wrap{max-width:1180px;margin:0 auto;padding:0 max(16px,env(safe-area-inset-left,0px)) 0 max(16px,env(safe-area-inset-right,0px))}'
           '.ffpr h2{margin:0 0 6px}.ffpr h3{margin:26px 0 4px;font-size:18px}.ffpr .ffpr-note{color:#4b5563;margin:0 0 4px;max-width:70ch}'
           '.ffpr .ffpr-scroll{overflow-x:auto;margin-top:10px;-webkit-overflow-scrolling:touch}'
           '.ffpr table{width:100%;border-collapse:collapse;min-width:460px;font-size:15px}'
           '.ffpr th,.ffpr td{border-bottom:1px solid #e5e7eb;padding:11px 10px;text-align:left;white-space:nowrap}'
           '.ffpr th{font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:#6b7280;font-weight:700}'
           '.ffpr td small{color:#6b7280;font-weight:400}'
           '@media (max-width:600px){.ffpr .sz{display:none}.ffpr table{min-width:0;font-size:14px}.ffpr th,.ffpr td{padding:10px 6px}}.ffpr .ffpr-how{margin-top:22px;color:#4b5563;font-size:14px;max-width:75ch}</style>')
    sec = (f'<!-- ff-prices:start (scripts/society-price-section.py; private ads, published as medians only) -->'
           f'<section class="ffpr" id="prices" aria-labelledby="ffpr-title">{css}<div class="wrap">'
           f'<h2 id="ffpr-title">Rent and prices in {E(name)}</h2>'
           f'<p class="ffpr-note">What {home or "flat"}s in {E(name)} are asking, from {sum(n_ads.values())} broker ads that Family&amp;Flats read between '
           f'{dt(first)} and {dt(latest)}. The same flat advertised by several brokers counts once.</p>')
    if rows['Lease']:
        sec += (f'<h3>Monthly rent</h3><div class="ffpr-scroll"><table><thead><tr><th>Home</th><th>Typical rent</th><th>Most ads</th>{'<th class="sz">Typical size</th>' if sized else ''}</tr></thead>'
                f'<tbody>{"".join(rows["Lease"])}</tbody></table></div>')
    if rows['Sale']:
        sec += (f'<h3>Asking price to buy</h3><div class="ffpr-scroll"><table><thead><tr><th>Home</th><th>Typical price</th><th>Most ads</th>{'<th>Per sq ft</th><th class="sz">Typical size</th>' if sized else ''}</tr></thead>'
                f'<tbody>{"".join(rows["Sale"])}</tbody></table></div>')
    sec += ('<p class="ffpr-how">Typical = the middle ad (median). Most ads = the middle 60%. These are <b>asking</b> figures, not final deal prices' + ('; ' if sized else '. ') +
            ('sizes are as advertised. ' if sized else '') + 'No flat number, tower, floor or broker is shown. Tell us the home you want and we confirm the current figure with the owner before any visit.</p>'
            '</div></section><!-- ff-prices:end -->')
    return sec, faqs


def main():
    proj, name, src = sys.argv[1], sys.argv[2], sys.argv[3]
    ads = [a for a in json.load(open(src)) if a.get('price') and a.get('bhk') and a.get('d')]
    if len(ads) < 25:
        sys.exit(f'too few ads ({len(ads)})')
    sec, faqs = build(name, ads, sys.argv[4] if len(sys.argv) > 4 else '')
    f = f'{proj}/index.html'
    s = open(f, encoding='utf-8').read()
    s = re.sub(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->\n*', '', s, flags=re.S)
    old_widget = re.search(r'  <section class="vvpr-prices".*?</section>\n', s, re.S)  # VV's old script-filled 'Prices right now'
    anchor = next((a for a in ('  <!-- ff-owner:start -->', '<!-- ff-owner:start -->', '  <section class="section pjb-near" id="nearby"') if a in s), '-')
    if old_widget:
        s = s[:old_widget.start()] + '  ' + sec + '\n' + s[old_widget.end():]
    elif anchor in s:
        s = s.replace(anchor, '  ' + sec + '\n\n' + anchor, 1)
    else:
        sys.exit('anchor not found')
    # No FAQ markup for these figures: Google wants FAQ markup only for questions shown on the page, and the
    # tables say it more cleanly than ten near-identical questions (premium, not yellow pages).
    open(f, 'w', encoding='utf-8').write(s)
    print('PRICE_SECTION_OK', f, len(faqs), 'questions')


if __name__ == '__main__':
    main()
