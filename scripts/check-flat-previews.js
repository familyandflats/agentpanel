#!/usr/bin/env node
/* Family&Flats link check (Arun 1 Dec 2026, after the 30 Nov staircase-photo preview on Manish's link).
   Every verified flat page must show ITS OWN preview when the link is shared on WhatsApp / Facebook:
   - og:image = the flat's own photo 1 (or the logo when the flat has no photos yet), and the file exists
   - og:title and <title> say "Duplex" / "Penthouse" when the flat is one, never "0 sq ft"
   - og:title, og:description, og:url present
   Usage:  node scripts/check-flat-previews.js            (files in this folder; used before deploy)
           node scripts/check-flat-previews.js --live URL (the live site, as WhatsApp reads it; used after deploy)
   Exit code 1 on any problem, so the deploy stops / turns red. */
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const ROOT = path.resolve(__dirname, "..");
const SITE = "https://familyandflats.com";
const liveIdx = process.argv.indexOf("--live");
const LIVE = liveIdx > -1 ? (process.argv[liveIdx + 1] || SITE).replace(/\/$/, "") : "";
// --only ID,ID  checks just those flats; --json FILE  writes [{id, url, ok, problems, title, price, size}] (used by the photo job
// to tell Arun "link ready to send", 1 Dec 2026)
const argOf = (n) => { const i = process.argv.indexOf(n); return i > -1 ? process.argv[i + 1] || "" : ""; };
const ONLY = argOf("--only") ? new Set(argOf("--only").split(",").map((x) => x.trim()).filter(Boolean)) : null;
const JSON_OUT = argOf("--json");

function load(rel) { const ctx = { window: {} }; vm.runInNewContext(fs.readFileSync(path.join(ROOT, rel), "utf8"), ctx); return ctx.window; }
const all = (load("assets/data/listings.js").FF_LISTINGS || []).concat(load("assets/data/verified-listings.js").FF_VERIFIED_LISTINGS || []);
const meta = (html, prop) => { const m = html.match(new RegExp(`<meta (?:property|name)="${prop}" content="([^"]*)"`)); return m ? m[1] : null; };
const titleOf = (html) => { const m = html.match(/<title>([^<]*)<\/title>/); return m ? m[1] : ""; };
const UA = "WhatsApp/2.23.20.0 A";  // fetch the page the way WhatsApp's preview does

async function getText(url) {
  const r = await fetch(url, { headers: { "User-Agent": UA }, redirect: "follow" });
  return { status: r.status, text: await r.text() };
}
async function head(url) {
  const r = await fetch(url, { method: "GET", headers: { "User-Agent": UA }, redirect: "follow" });
  const ct = r.headers.get("content-type") || ""; await r.arrayBuffer();
  return { status: r.status, ct };
}

(async () => {
  const problems = [], ok = [], results = [];
  for (const item of all) {
    if (!item || !item.detailUrl || !/verified/i.test(item.status || "")) continue;
    if (ONLY && !ONLY.has(item.id)) continue;
    const rel = item.detailUrl.replace(/^\//, "") + (/\.html$|\/$/.test(item.detailUrl) ? "" : ".html");
    const file = path.join(ROOT, rel);
    if (!fs.existsSync(file)) continue;
    const words = (item.bhk || "") + " " + (item.title || "");
    const first = (item.gallery && item.gallery[0]) || item.image || "";
    const wantImg = first ? SITE + first : null;
    let html, where = item.detailUrl;
    if (LIVE) {
      const url = LIVE + item.detailUrl;
      try { const r = await getText(url); if (r.status !== 200) { problems.push(`${where}: live page answers ${r.status}`); continue; } html = r.text; }
      catch (e) { problems.push(`${where}: live page did not load (${e.message})`); continue; }
    } else html = fs.readFileSync(file, "utf8");
    const bad = [];
    const img = meta(html, "og:image"), ogt = meta(html, "og:title"), ogd = meta(html, "og:description"), ogu = meta(html, "og:url"), t = titleOf(html);
    if (!img) bad.push("no preview photo (og:image)");
    else if (wantImg && img !== wantImg) bad.push(`preview photo is ${img.replace(SITE, "")}, should be the flat's photo 1 ${first}`);
    else if (!wantImg && !/logo/i.test(img)) bad.push(`flat has no photos but preview photo is ${img.replace(SITE, "")} (should be the logo)`);
    if (img && img.startsWith(SITE)) {
      const imgRel = img.slice(SITE.length).replace(/^\//, "");
      if (!LIVE && !fs.existsSync(path.join(ROOT, decodeURIComponent(imgRel)))) bad.push(`preview photo file missing: /${imgRel}`);
      if (LIVE) { try { const h = await head(LIVE + "/" + imgRel); if (h.status !== 200 || !/^image\//.test(h.ct)) bad.push(`preview photo answers ${h.status} ${h.ct}`); } catch (e) { bad.push(`preview photo did not load (${e.message})`); } }
    }
    if (!ogt) bad.push("no preview title (og:title)");
    if (!ogd) bad.push("no preview description (og:description)");
    if (!ogu) bad.push("no og:url");
    for (const [name, v] of [["preview title", ogt || ""], ["page title", t]]) {
      if (/duplex/i.test(words) && !/duplex/i.test(v)) bad.push(`${name} misses "Duplex": ${v}`);
      if (/penthouse/i.test(words) && !/penthouse/i.test(v)) bad.push(`${name} misses "Penthouse": ${v}`);
      if (/\b0 sq/i.test(v)) bad.push(`${name} shows 0 sq ft: ${v}`);
    }
    if (bad.length) problems.push(`${where}: ${bad.join("; ")}`); else ok.push(where);
    results.push({ id: item.id, url: SITE + item.detailUrl, ok: !bad.length, problems: bad, title: ogt || t, price: item.price || "", size: item.size || "" });
  }
  if (JSON_OUT) fs.writeFileSync(JSON_OUT, JSON.stringify(results, null, 1));
  console.log(`Flat link check (${LIVE ? "live " + LIVE : "files"}): ${ok.length} OK, ${problems.length} with problems`);
  for (const p of problems) console.log("  PROBLEM " + p);
  if (problems.length) { console.log("FLAT_PREVIEW_CHECK=FAIL"); process.exit(1); }
  console.log("FLAT_PREVIEW_CHECK=PASS");
})();
