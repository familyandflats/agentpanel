#!/usr/bin/env python3
"""The same 'Rent and prices' section on every ready-to-move society page (Arun 24 Dec 2026 11:37: rent table and sale
table "look same/similar"). Real rows written by society-price-section.py stay as they are. A size without enough
recent ads gets an "Ask us" row (<tr class="ask">), and a society without any ads gets both tables with "Ask us".
Never a guessed figure: every reader of these tables only takes plain <tr> rows, so "Ask us" is never used as a price.

Usage: python3 scripts/society-price-fill.py            (all ready societies; run again after society-price-section.py)
"""
import html
import importlib.util
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
spec = importlib.util.spec_from_file_location('sps', os.path.join(ROOT, 'scripts/society-price-section.py'))
sps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sps)
HEAD = {'rent': ('Monthly rent', ['Home', 'Typical rent', 'Most ads', 'Typical size']),
        'sale': ('Asking price to buy', ['Home', 'Typical price', 'Most ads', 'Per sq ft', 'Typical size'])}


def css():
    ads = [{'type': 'Lease', 'bhk': 2, 'price': 1, 'size': 1, 'd': '2026-12'}] * 5
    c = re.search(r'<style>.*?</style>', sps.build('x', ads)[0], re.S).group(0)
    return c.replace('</style>', '.ffpr .ask td{color:#4b5563}.ffpr .ask a{color:#13804A;font-weight:700}</style>')


def table(kind, old, labels, uc=False):
    """uc (Arun 24 Dec 2026 11:54): under-construction and new-launch societies show the same two tables; nobody can rent
    a flat that is not built, so every rent row says "After possession"."""
    title, heads = HEAD[kind]
    n = len(heads)
    real = {}
    for row in re.findall(r'<tr><td.*?</tr>', old, re.S):
        cells = re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)
        cells = cells + ['–'] * (n - len(cells))
        real[cells[0]] = '<tr>' + ''.join(f'<td class="sz">{c}</td>' if i == n - 1 else f'<td>{c}</td>' for i, c in enumerate(cells)) + '</tr>'
    num = lambda x: (re.match(r'(\d+)', x) or [None, '99'])[1]
    rows = dict(real)
    for lab in labels:
        if num(lab) != '99' and any(num(r) == num(lab) for r in real):
            continue
        mid = '<td>On request</td>' + ('<td>–</td>' if n == 5 else '')
        if uc and kind == 'rent':
            rows.setdefault(lab, f'<tr class="ask"><td>{E(lab)}</td><td>After possession</td><td>–</td><td class="sz">–</td></tr>')
            continue
        rows.setdefault(lab, f'<tr class="ask"><td>{E(lab)}</td><td><a href="#enquire">Ask us</a></td>{mid}<td class="sz">–</td></tr>')
    order = sorted(rows, key=lambda x: (int(num(x)), x))
    th = ''.join(f'<th class="sz">{h}</th>' if i == n - 1 else f'<th>{h}</th>' for i, h in enumerate(heads))
    return f'<h3>{title}</h3><div class="ffpr-scroll"><table><thead><tr>{th}</tr></thead><tbody>{"".join(rows[k] for k in order)}</tbody></table></div>'


def section(s, P):
    name = P['name']
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', s, re.S)
    old = m.group(0) if m else ''
    home = P.get('home', 'flat')
    base = [b for b in P['bhk']]
    lab = lambda b: b if home == 'flat' or home in b.lower() or not b[0].isdigit() else f'{b} {home}'
    sale_l = [lab(b) for b in base]
    rent_l = [x for x in sale_l if x != 'Plot']
    uc = P.get('stage') in ('under-construction', 'new-launch')
    note = re.search(r'<p class="ffpr-note">.*?</p>', old, re.S)
    if 'read between' in old:
        note, how = note.group(0), re.search(r'<p class="ffpr-how">.*?</p>', old, re.S).group(0)
    else:
        note = (f'<p class="ffpr-note">We do not have enough recent ads for {E(name)} to publish a fair figure yet. Tell us the size you want and '
                + ('we check today’s price with the developer, or with an owner reselling a booking.</p>' if uc else 'we check today’s asking rent or price with the owner.</p>'))
        how = ('<p class="ffpr-how">We publish a figure only when enough recent ads support it, and we never guess. No flat number, tower, floor or '
               'broker is shown. We confirm the current figure with the owner before any visit.</p>')
    part = old.split('<h3>Asking price to buy</h3>')
    return ('<!-- ff-prices:start (scripts/society-price-section.py + society-price-fill.py; private ads, published as medians only) -->'
            f'<section class="ffpr" id="prices" aria-labelledby="ffpr-title">{css()}<div class="wrap"><h2 id="ffpr-title">Rent and prices in {E(name)}</h2>'
            + note + table('rent', part[0] if not uc else '', rent_l, uc) + table('sale', part[1] if len(part) > 1 else '', sale_l) + how
            + '</div></section><!-- ff-prices:end -->')


def main():
    data = json.load(open(os.path.join(ROOT, 'scripts/project-pages.json'), encoding='utf-8'))['projects']
    todo = {k: v for k, v in data.items() if v.get('stage') in ('ready', 'under-construction', 'new-launch') and v.get('fullFaq')}
    todo['ireo-victory-valley'] = {'name': 'IREO Victory Valley', 'bhk': ['2 BHK', '3 BHK', '4 BHK', '5 BHK']}
    changed = 0
    for slug, P in todo.items():
        f = os.path.join(ROOT, 'projects', slug, 'index.html')
        raw = open(f, encoding='utf-8', newline='').read()
        s = raw.replace('\r\n', '\n')
        sec = section(s, P)
        if 'ff-prices:start' in s:
            s = re.sub(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', lambda _: sec, s, count=1, flags=re.S)
        else:
            a = '<!-- ff-owner:start -->'
            assert s.count(a) == 1, slug
            s = s.replace(a, '  ' + sec + '\n\n' + a, 1)
        s = s.replace('\n', '\r\n') if '\r\n' in raw else s
        if s != raw:
            open(f, 'w', encoding='utf-8', newline='').write(s)
            changed += 1
    print(f'PRICE_FILL_DONE societies={len(todo)} changed={changed}')


if __name__ == '__main__':
    main()
