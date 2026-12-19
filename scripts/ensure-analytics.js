#!/usr/bin/env node
/* Every page carries the Google Analytics tag (Arun 2 Dec 2026 07:00: GA connected, but 116 of 334 pages had no tag,
   among them the home page, every society page and every flat page, so their visits were never counted).
   Adds the tag right after <head> where it is missing; pages that have it are untouched. Runs before every deploy.
   Usage: node scripts/ensure-analytics.js [--check]   (--check: list pages without it, exit 1 if any) */
"use strict";
const fs = require("fs"), path = require("path");
const ID = "G-FEF64E6YTW";
const TAG = `<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=${ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  if (!/(^|\\.)familyandflats\\.com$/.test(location.hostname)) window['ga-disable-G-FEF64E6YTW'] = true;  // count only the live site, not test copies
  gtag('js', new Date());

  gtag('config', '${ID}');
</script>
`;
const SKIP = /(^|\/)(_familyflats_redesign_stage|node_modules|\.git|\.github|preview|_src)(\/|$)|\/\.mock-|^\.mock-/;
const check = process.argv.includes("--check");
const root = path.resolve(__dirname, "..");
const missing = [];
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name), rel = path.relative(root, p);
    if (SKIP.test(rel)) continue;
    if (e.isDirectory()) walk(p);
    else if (/\.html?$/i.test(e.name)) {
      const s = fs.readFileSync(p, "utf8");
      if (s.includes(ID) || !/<head(\s[^>]*)?>/i.test(s)) continue;   // has it, or a fragment without <head>
      if (/http-equiv=["']refresh/i.test(s) && s.length < 2000) continue;   // tiny redirect pages
      missing.push(rel);
      if (!check) fs.writeFileSync(p, s.replace(/<head(\s[^>]*)?>/i, (m) => m + "\n" + TAG));
    }
  }
})(root);
console.log(JSON.stringify({ [check ? "missing" : "added"]: missing.length, pages: missing.slice(0, 15) }));
if (check && missing.length) process.exit(1);
