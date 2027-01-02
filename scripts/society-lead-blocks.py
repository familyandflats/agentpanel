#!/usr/bin/env python3
"""Lead blocks for society pages (Arun, 24 Dec 2026): 'what flats rent for' strip under the hero (only where the page has a
#prices section) and an 'Own a flat here?' form. Safe to re-run; generate-project-pages.py keeps both blocks (keep_shell).

Usage: python3 scripts/society-lead-blocks.py <slug> [<slug> ...]   or   --all
"""
import hashlib
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
WA = '919319305800'


def ver(rel):
    return hashlib.md5(open(os.path.join(ROOT, rel), 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:8]


def rows(sec, title):
    m = re.search(r'<h3>' + re.escape(title) + r'</h3>.*?<tbody>(.*?)</tbody>', sec, re.S)
    out = []
    for r in re.findall(r'<tr>(.*?)</tr>', m.group(1) if m else '', re.S):
        c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
        out.append((c[0], c[1].replace('/month', ''), c[2]))
    return out


def rent_strip(s, name, bhk=(), home='flat', uc=False):
    """The same strip on every ready-to-move page (Arun 24 Dec 2026 11:36). Rents only from the page's own price table;
    a society without a rent table shows its flat sizes with "Ask for today's rent". Never a guessed figure."""
    m = re.search(r'<!-- ff-prices:start.*?<!-- ff-prices:end -->', s, re.S)
    sec = m.group(0) if m else ''
    rent = rows(sec, 'Monthly rent') if not uc else []
    w = re.search(r'What (\w+)s in ', sec)
    home = w.group(1) if w else home
    card = lambda b, big, small: (f'<li><a href="#enquire" data-lead-type="LEASE" data-lead-bhk="{E(b)}"><span>{E(b)}</span><b>{E(big)}</b>'
                                  f'<small>{E(small)}</small><em>Ask for this</em></a></li>')
    if uc:   # Arun 24 Dec 2026 11:54: the same strip, with sale prices, because these homes cannot be rented yet
        sale = {r[0]: r[2] for r in rows(sec, 'Asking price to buy')}
        cards = ''.join(card(b, sale.get(b, 'Ask for today\u2019s price'), 'to buy, most ads' if b in sale else 'checked for you') for b in bhk)
        cards = cards.replace('data-lead-type="LEASE"', 'data-lead-type="BUY"')
        note = ('We check the current price and payment plan before you book. '
                + ('<a href="#prices">See all prices</a>' if sale else '<a href="#enquire">Ask for the current price</a>'))
        return ('<!-- ff-rent-strip:start -->\n  <section class="ffl-rents" aria-labelledby="ffl-rents-h"><div class="ffl-wrap">'
                f'<h2 id="ffl-rents-h">What {home}s in {E(name)} cost</h2><ul>{cards}</ul><p>{note}</p>'
                '</div></section>\n<!-- ff-rent-strip:end -->\n')
    if rent:
        upto = re.search(r' and ((?:\d+ )?\w+ \d{4})\.', sec)
        newer = re.search(r'are newer: \d+ broker ads of (?:\w+ and )?(\w+ \d{4})\.', sec)   # 2 Jan 2027: some rows read later than the rest
        cards = ''.join(card(b, r, 'a month') for b, _, r in rent)
        note = (f'What most ads ask{", some up to " + newer.group(1) if newer else ", up to " + upto.group(1) if upto else ""}. We confirm the current rent with the owner before you visit. '
                '<a href="#prices">See all rents and sale prices</a>')
    else:
        cards = ''.join(card(b, 'Ask for today\u2019s rent', 'checked with the owner') for b in bhk)
        note = ('Tell us the size and budget. We check the current rent with the owner before you visit. '
                + ('<a href="#prices">See sale prices</a>' if 'read between' in sec else '<a href="#enquire">Ask for current rents</a>'))
    if not cards:
        return ''
    return ('<!-- ff-rent-strip:start -->\n  <section class="ffl-rents" aria-labelledby="ffl-rents-h"><div class="ffl-wrap">'
            f'<h2 id="ffl-rents-h">What {home}s in {E(name)} rent for</h2>'
            f'<ul>{cards}</ul>'
            f'<p>{note}</p>'
            '</div></section>\n<!-- ff-rent-strip:end -->\n')


def owner_block(name, uc, bhk, home='flat'):
    from urllib.parse import quote
    wa = lambda t: f'https://wa.me/{WA}?text={quote(t)}'
    opts = ''.join(f'<option>{E(b)}</option>' for b in bhk)
    radios = ('' if uc else '<label><input type="radio" name="ffo-type" value="LET" checked><span>Rent it out</span></label>') + \
             f'<label><input type="radio" name="ffo-type" value="SELL"{" checked" if uc else ""}><span>Sell it</span></label>'
    what = 'sell' if uc else 'rent out or sell'
    return ('<!-- ff-owner:start -->\n  <section class="ffl-owner" id="owners" aria-labelledby="ffl-owner-h"><div class="ffl-wrap ffl-owner-in">'
            f'<div><h2 id="ffl-owner-h">Own a {home} in {E(name)}?</h2>'
            f'<p>Tell us once. We help you {what} it, and you deal with one person from start to finish.</p>'
            + ('<ul><li>An honest price, based on what similar homes here are asking</li><li>We talk to buyers and handle the visits</li><li>Help with the paperwork up to the transfer</li></ul>' if uc else
               '<ul><li>An honest price, based on what similar homes here are asking</li><li>Photos and video taken by our team</li><li>We talk to tenants and buyers and handle the visits</li><li>Paperwork handled up to handover</li></ul>') +
            '<p class="ffl-trust">Rated 5.0 on Google by 100+ clients. HARERA registered.</p></div>'
            f'<form id="ffo-form" data-project="{E(name)}" novalidate><fieldset><legend>I want to</legend><div class="ffl-seg">{radios}</div></fieldset>'
            f'<label for="ffo-bhk">Size<select id="ffo-bhk"><option value="">Choose</option>{opts}</select></label>'
            '<label for="ffo-name">Your name<input id="ffo-name" autocomplete="name"></label>'
            '<label for="ffo-phone">Mobile (WhatsApp)<input id="ffo-phone" type="tel" inputmode="tel" autocomplete="tel"></label>'
            '<input class="vv-hp" id="ffo-company" tabindex="-1" autocomplete="off" aria-hidden="true" aria-label="Company">'
            '<p class="ffl-err" id="ffo-err" role="alert"></p>'
            '<button type="submit" id="ffo-send">Get a call back</button>'
            '<p class="ffl-small">By sending this you agree that Family&amp;Flats may contact you about your home. We do not share your number with other agents.</p>'
            f'<p class="ffl-small">Prefer WhatsApp? <a href="{wa(f"Hi Family&Flats, I own a {home} in {name}. I want to {what} it.")}" target="_blank" rel="noopener">Message us</a></p>'
            '</form></div></section>\n<!-- ff-owner:end -->\n\n')


def apply(slug, P):
    f = os.path.join(ROOT, 'projects', slug, 'index.html')
    raw = open(f, encoding='utf-8', newline='').read()
    s = raw.replace('\r\n', '\n')
    s = re.sub(r'<!-- ff-rent-strip:start -->.*?<!-- ff-rent-strip:end -->\n', '', s, flags=re.S)
    s = re.sub(r'<!-- ff-owner:start -->.*?<!-- ff-owner:end -->\n\n', '', s, flags=re.S)
    name, uc = P['name'], P.get('stage') in ('under-construction', 'new-launch')
    a = '  <section id="Ready-to-move" class="section">'
    assert s.count(a) == 1, slug
    # The full price table always sits lower down, before the owner form; the strip stands under the search bar
    if 0 < s.find('<!-- ff-prices:start') < s.find(a):
        pm = re.search(r'  <!-- ff-prices:start.*?<!-- ff-prices:end -->\n+', s, re.S)
        s = s[:pm.start()] + s[pm.end():]
        near_ = next(x for x in ('<!-- ff-nearby:start -->', '  <section class="section pjb-near" id="nearby"', '<section class="section" id="enquire">') if x in s)
        s = s.replace(near_, pm.group(0) + near_, 1)
    ready = P.get('stage') == 'ready'
    s = s.replace(a, (rent_strip(s, name, P['bhk'] if ready or uc else (), P.get('home', 'flat'), uc) if ready or 'ff-prices:start' in s else '') + a)
    b = '<!-- ff-nearby:start -->' if '<!-- ff-nearby:start -->' in s else '  <section class="section pjb-near" id="nearby"' if 'id="nearby"' in s else '<section class="section" id="enquire">'
    assert s.count(b) == 1, slug
    s = s.replace(b, owner_block(name, uc, P['bhk'], 'home' if re.search('villa|plot|floor', P.get('kind') or '') else 'flat') + b)
    css = f'<link rel="stylesheet" href="/assets/css/ff-society-leads.css?v={ver("assets/css/ff-society-leads.css")}">\n'
    js = f'<script src="/assets/js/ff-society-leads.js?v={ver("assets/js/ff-society-leads.js")}"></script>\n'
    s = re.sub(r'<link rel="stylesheet" href="/assets/css/ff-society-leads\.css[^>]*>\n', '', s)
    s = re.sub(r'<script src="/assets/js/ff-society-leads\.js[^>]*></script>\n', '', s)
    s = s.replace('<meta property="og:type"', css + '<meta property="og:type"', 1)
    s = s.replace('</body>', js + '</body>', 1)
    if '\r\n' in raw:
        s = s.replace('\n', '\r\n')
    if s != raw:
        open(f, 'w', encoding='utf-8', newline='').write(s)
    print(slug, 'rent strip' if 'ff-rent-strip:start' in s else 'no rent data', '| owner block')


if __name__ == '__main__':
    data = json.load(open(os.path.join(ROOT, 'scripts/project-pages.json'), encoding='utf-8'))['projects']
    # Victory Valley has its own page builder, so its facts are given here
    data['ireo-victory-valley'] = {'name': 'IREO Victory Valley', 'stage': 'ready', 'bhk': ['2 BHK', '3 BHK', '4 BHK', 'Penthouse'], 'kind': 'apartments'}
    for slug in (data if sys.argv[1:] == ['--all'] else sys.argv[1:]):
        apply(slug, data[slug])
