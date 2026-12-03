#!/usr/bin/env python3
"""Deploy guard (Arun 3 Dec 2026): every ?v= on our own CSS/JS/data files must be the first 8 characters of that
file's md5. 21 pages once loaded an old listings.js, so a hidden flat kept showing and a photo path broke.
Only 8-hex versions are checked (older date-style versions are left alone). Exit 1 lists every wrong one.
--fix rewrites every wrong ?v= to the right one (use after changing a file)."""
import glob, hashlib, os, re, sys

SKIP = re.compile(r"(^|/)(_archive|_backup|node_modules|\.git)")
FIX = "--fix" in sys.argv
bad, seen, fixed = [], {}, 0
for page in glob.glob("**/*.html", recursive=True):
    if SKIP.search(page):
        continue
    text = open(page, encoding="utf-8", errors="ignore", newline="").read()
    pat = re.compile(r'(["\'(/])((?:assets|projects)/[^"\'?#\s)]+\.(?:js|css))\?v=([0-9a-f]{8})\b')
    if FIX:
        def put(m):
            path = m.group(2)
            if not os.path.exists(path):
                return m.group(0)
            h = seen.setdefault(path, hashlib.md5(open(path, "rb").read()).hexdigest()[:8])
            return f"{m.group(1)}{path}?v={h}"
        new = pat.sub(put, text)
        if new != text:
            open(page, "w", encoding="utf-8", newline="").write(new); fixed += 1
        continue
    for _, path, ver in pat.findall(text):
        if not os.path.exists(path):
            continue
        if path not in seen:
            seen[path] = hashlib.md5(open(path, "rb").read()).hexdigest()[:8]
        if ver != seen[path]:
            bad.append(f"{page}: {path}?v={ver} (file is {seen[path]})")
if FIX:
    print(f"ASSET_VERSIONS: fixed {fixed} pages"); sys.exit(0)
if bad:
    print("ASSET_VERSIONS: FAIL, pages point to an old copy:\n" + "\n".join(sorted(set(bad))[:200]))
    sys.exit(1)
print(f"ASSET_VERSIONS: PASS ({len(seen)} files)")
