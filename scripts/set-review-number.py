#!/usr/bin/env python3
"""One Google review number for the whole website (Arun 28 Dec 2026, 12:33: "as reviews are growing this should also
increase and show the real numbers"; 13:08 "yes" to: 01 reads Google every day at 11:17, 02 puts a changed number live).

  python3 scripts/set-review-number.py 113 5.0 112 2026-12-28     count, rating, five-star reviews, day it was read on Google
  python3 scripts/set-review-number.py --check                    exit 1 if a page shows another number than assets/data/reviews.js

Only a number really seen on Google. The source is assets/data/reviews.js (home page); pages carry the number as plain
text between data-ff-reviews tags, so it is there without scripts."""
import datetime, glob, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SRC = 'assets/data/reviews.js'
PAGES = sorted(glob.glob('sell/*/index.html')) + ['reviews.html']


def source():
    t = open(SRC, encoding='utf-8').read()
    g = lambda k, p: re.search(r'^  %s: "?(%s)"?,' % (k, p), t, re.M)[1]
    return g('count', r'\d+'), g('rating', r'[\d.]+'), g('checked', r'[\d-]+')


def fill(t, count, rating, day):
    d = datetime.date.fromisoformat(day)
    val = {'count': count, 'rating': rating, 'day': f'{d.day} {d:%B %Y}'}
    return re.sub(r'(<(\w+) data-ff-reviews="(count|rating|day)">)[^<]*(</\2>)', lambda m: m[1] + val[m[3]] + m[4], t)


check = sys.argv[1:] == ['--check']
if not check:
    count, rating, five, day = sys.argv[1:]
    assert re.fullmatch(r'\d{2,4}', count) and re.fullmatch(r'[1-5]\.\d', rating) and int(five) <= int(count)
    assert datetime.date.fromisoformat(day) <= datetime.date.today() + datetime.timedelta(days=1)
    old = source()
    if abs(int(count) - int(old[0])) > 30:
        sys.exit(f'STOP: {old[0]} -> {count} is a big jump. Look at Google again.')
    t = open(SRC, encoding='utf-8', newline='').read()
    for k, v in (('rating', rating), ('count', count), ('five', five), ('checked', f'"{day}"')):
        t, n = re.subn(r'(?m)^(  %s: )[^,\r\n]+,' % k, lambda m: m[1] + v + ',', t)
        assert n == 1, k
    t = re.sub(r'\(checked [^)]*\)', f'({day}: {rating} from {count}, {five} five-star; scripts/set-review-number.py)', t, count=1)
    open(SRC, 'w', encoding='utf-8', newline='').write(t)
bad = []
for f in PAGES:
    t = open(f, encoding='utf-8', newline='').read()
    assert 'data-ff-reviews="count"' in t, f
    new = fill(t, *source())
    if new != t:
        bad.append(f)
        if not check:
            open(f, 'w', encoding='utf-8', newline='').write(new)
if not check:
    subprocess.run([sys.executable, '.github/scripts/check_asset_versions.py', '--fix'], check=True)
print(f'REVIEW_NUMBER{"_CHECK" if check else ""} {source()} pages={len(PAGES)} ' + (f'wrong={bad}' if check else f'changed={bad}'))
sys.exit(1 if check and bad else 0)
