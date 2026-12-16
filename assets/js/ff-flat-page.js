(function () {
  "use strict";
  var root = document.getElementById("ffp-root");
  if (!root) return;
  var id = document.body.getAttribute("data-flat-id");
  var all = (window.FF_LISTINGS || []).concat(window.FF_VERIFIED_LISTINGS || []);
  var item = null;
  all.forEach(function (i) { if (i && i.id === id && /verified/i.test(i.status || "")) item = i; });   // later list wins
  if (!item) return;
  // 11 Dec 2026 (Arun 13:41): new listings take enquiries on WhatsApp 93193 05800 (item.wa) with no public call
  // number ("a caller expects an instant answer"); older flats keep 93193 05800 and its Call button.
  var PHONE = item.wa || "919319305800";
  var WA_ONLY = !!item.wa;
  // The page's floating WhatsApp button and footer phone follow this flat's number too (the shared footer can be put
  // in again by main.js after this runs, so it is applied again once the page has loaded).
  function useFlatNumber() {
    if (typeof document.querySelector !== "function" || typeof document.querySelectorAll !== "function") return;  // the page writer's small document
    var fl = document.querySelector(".ff-whatsapp-float");
    if (fl) fl.setAttribute("href", "https://wa.me/" + PHONE + "?text=" + encodeURIComponent("Hi Family&Flats, I am interested in Property ID " + (item.ref || item.id) + "."));
    var waShow = "+91 " + PHONE.slice(-10, -5) + " " + PHONE.slice(-5);
    Array.prototype.forEach.call(document.querySelectorAll("[data-site-phone-link]"), function (a) {
      a.setAttribute("href", "https://wa.me/" + PHONE); a.setAttribute("target", "_blank"); a.setAttribute("rel", "noopener");
      var sp = a.querySelector("[data-site-phone]"); if (sp) sp.textContent = "WhatsApp " + waShow;
    });
  }
  if (WA_ONLY) {
    useFlatNumber();
    if (typeof window.addEventListener === "function") window.addEventListener("load", function () { useFlatNumber(); setTimeout(useFlatNumber, 1500); });
  }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function num(s) { var m = String(s || "").replace(/,/g, "").match(/(\d+(?:\.\d+)?)/); return m ? +m[1] : 0; }
  var isLease = item.type === "Lease";
  var gallery = (item.gallery && item.gallery.length ? item.gallery : [item.image]).filter(Boolean);
  var caps = item.captions || [];
  // 14 Nov 2026 (Arun): a flat can be verified by us before we have photos; it still gets its own page.
  var hasPhotos = gallery.length > 0;
  // 1 Dec 2026 (Arun, A2): the flat video is the first tile of the gallery, played right here.
  var vid = item.video && item.video.src ? item.video : null;
  var bhk = num(item.bhk), size = num(item.size);
  var priceText = String(item.price || "").replace(/^Rs\.?\s*/i, "₹");
  var cr = /cr/i.test(item.price || "") ? num(item.price) * 1e7 : 0;
  var psf = cr && size ? "₹" + (Math.round(cr / size / 100) * 100).toLocaleString("en-IN") + " per sq. ft." : "";
  var kindTxt = (item.bhk || "") + " " + (item.title || "");
  // 12 Dec 2026 (Arun 13:54): every heading names the furnishing the same way; not known = "Semi Furnished".
  function furnWord(f) { f = String(f || ""); return /unfurn/i.test(f) ? "Unfurnished" : /full|fully/i.test(f) ? "Fully Furnished" : "Semi Furnished"; }
  var kind = item.underConstruction ? bhk + " BHK Flat" : /penthouse/i.test(kindTxt) ? bhk + " BHK " + (/duplex/i.test(kindTxt) ? "Duplex " : "") + "Penthouse" : bhk + " BHK " + furnWord(item.furnishing) + " " + (/duplex/i.test(kindTxt) ? "Duplex" : "Flat");  // 30 Nov 2026 (Arun): a duplex says Duplex  // 18 Nov 2026 (Arun): "2 BHK Fully Furnished Flat for Rent"
  // 12 Dec 2026 (Arun): the heading is the flat ("4 BHK Semi Furnished Flat for Sale"), the society on its own line
  // under it, then the address. h1 (with "in <society>") still names the page for search and sharing.
  var h1 = kind + " " + (isLease ? "for Rent" : "for Sale") + " in " + item.project;
  var pid = item.ref || item.id;  // 18 Nov 2026 (Arun): shown as "Property ID: 14257"; the internal FF-... code is never shown
  var msg = "Hi Family&Flats, I am interested in Property ID " + pid + " (" + bhk + " BHK, " + item.project + "). Please share details and a visit slot.";
  var wa = "https://wa.me/" + PHONE + "?text=" + encodeURIComponent(msg);
  var waPhotos = "https://wa.me/" + PHONE + "?text=" + encodeURIComponent("Hi Family&Flats, please share current photos of Property ID " + pid + " (" + bhk + " BHK, " + item.project + ").");
  var waUc = "https://wa.me/" + PHONE + "?text=" + encodeURIComponent("Hi Family&Flats, please share the floor plan and payment details of Property ID " + pid + " (" + bhk + " BHK, " + item.project + ").");
  // The page's own <title> (written by scripts/prerender-flat-pages.js) stays: it is unique per flat.
  if (!document.title) document.title = h1 + " | Family&Flats";

  // 18 Nov 2026 (Arun): "Available From 1 Dec 2026" shows as label Available From, value 1 Dec 2026
  var facts = [["Configuration", bhk + " BHK"], ["Area", size ? size.toLocaleString("en-IN") + " sq. ft." : "On request"], ["Floor", item.floor], ["Furnishing", item.furnishing], (/^available from\s+/i.test(item.availability || "") ? ["Available From", String(item.availability).replace(/^available from\s+/i, "")] : ["Availability", item.availability]), [isLease ? "Monthly rent" : "Asking price", priceText]];
  if (psf) facts.push(["Rate", psf.replace(" per sq. ft.", " / sq. ft.")]);
  // 13 Nov 2026 (Arun): balcony and entrance direction, car parkings and club membership on every flat page
  if (item.balconyFacing) facts.push(["Balcony faces", item.balconyFacing]);
  if (item.entranceFacing) facts.push(["Entrance faces", item.entranceFacing]);
  if (item.carParkings != null) facts.push(["Car parking", item.carParkings ? String(item.carParkings) : "None"]);
  if (item.clubMembership != null) facts.push(["Club membership", item.clubMembership ? "Yes" : "No"]);
  if ((item.features || []).length) facts.push(["Facing / view", item.features.join(", ")]);
  facts.push(["Project", item.project], ["Property ID", pid]);
  // 18 Nov 2026 (Arun): the floor is never disclosed unless he gives the wording for that flat (e.g. "Lower"); empty rows are not shown
  facts = facts.filter(function (f) { return f[1] != null && String(f[1]).trim() !== ""; });

  var others = all.filter(function (i) { return i && i.id !== item.id && i.projectSlug === item.projectSlug && /verified/i.test(i.status || "") && i.type === item.type && i.detailUrl; });
  var seen = {}; others = others.filter(function (i) { if (seen[i.id]) return false; seen[i.id] = 1; return true; });
  // T0190 (Arun 18 Nov 2026, design D): replaced by the two sections below (our verified flats first, then agent listings)
  others = [];

  // 30 Nov 2026 (Arun): "Watch this home": the flat's own Short (plays on the page) and its own posts on each handle.
  function thumbsHtml() {
    // 1 Dec 2026 18:25 (Arun): the video plays in the big viewer only; the grid beside it is photos only.
    var tiles = [].concat(gallery.map(function (src, n) { return '<button type="button" class="ffp-thumb" data-n="' + n + '" aria-label="Show photo ' + (n + 1) + '"><img src="' + esc(src) + '" alt="" loading="lazy"></button>'; }));
    // Computer: the grid beside the tall photo shows 8 tiles and a "+N" tile, so it ends level with the photo (no gap).
    // 1 Dec 2026 18:31 (Arun): one wide photo on top and two below, the second carrying "+N" (computer).
    if (tiles.length > 3) { var nextN = 2; tiles.splice(2, 0, '<button type="button" class="ffp-plus" data-n="' + nextN + '" aria-label="' + esc("See all " + gallery.length + " photos") + '"><img src="' + esc(gallery[nextN]) + '" alt="" loading="lazy"><span>+' + (gallery.length - 2) + '</span></button>'); }
    return tiles.join("");
  }
  // 1 Dec 2026 (Arun, design A2): all media sits in the gallery above; below it only this flat's own posts, one icon
  // per platform, under "Jahan dekhoge, mujhe hi paoge." Only links we have; no icon when a platform has no post yet.
  function seenCounts(root) {
    var box = root && root.querySelector(".ffh");
    if (!box || !window.fetch) return;
    fetch("/assets/data/social-stats.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (all) {
      var st = all && all[item.id];
      if (!st || !(st.total >= 100)) return;
      var n = function (v) { return v >= 100000 ? (v / 100000).toFixed(1).replace(/\.0$/, "") + "L" : v >= 1000 ? (v / 1000).toFixed(1).replace(/\.0$/, "") + "k" : String(v); };
      var seen = box.querySelector(".ffh-seen");
      seen.textContent = "Seen " + n(st.total).replace(/^(\d+)$/, function (x) { return Number(x).toLocaleString("en-IN"); }) + " times across our pages";
      seen.hidden = false;
      Object.keys(st.by || {}).forEach(function (p) {
        var a = box.querySelector('.ffh-ic[data-p="' + p + '"]');
        if (a && st.by[p] >= 100) { var s = document.createElement("span"); s.className = "ffh-n"; s.textContent = n(st.by[p]); a.appendChild(s); box.classList.add("hasn"); }
      });
    }).catch(function () {});
  }
  function socialBox() {
    var soc = item.social || {}, SOC = [["instagram", "fa-instagram", "Instagram", "#E1306C"], ["youtube", "fa-youtube", "YouTube", "#FF0000"], ["facebook", "fa-facebook-f", "Facebook", "#1877F2"], ["x", "fa-x-twitter", "X", "#000000"], ["threads", "fa-threads", "Threads", "#000000"], ["telegram", "fa-telegram", "Telegram", "#229ED9"], ["pinterest", "fa-pinterest-p", "Pinterest", "#E60023"], ["linkedin", "fa-linkedin-in", "LinkedIn", "#0A66C2"], ["bluesky", "fa-bluesky", "Bluesky", "#1185FE"], ["tumblr", "fa-tumblr", "Tumblr", "#36465D"], ["google", "fa-google", "Google", "#4285F4"]];
    // 3 Dec 2026 (Arun): until a flat has its own Google post, its Google icon opens our Google Business Profile.
    var soc0 = soc; soc = {}; for (var k0 in soc0) soc[k0] = soc0[k0]; if (!/^https:\/\//.test(soc.google || "")) soc.google = "https://www.google.com/maps/place/?q=place_id:ChIJb8AKtO0jDTkRE4GWvUA_n0I";
    var links = SOC.filter(function (k) { return /^https:\/\//.test(soc[k[0]] || ""); });
    if (!links.length) return "";
    // 16 Dec 2026 (Arun "total only"): real views, filled in by seenCounts() from /assets/data/social-stats.json, shown
    // only from 100 up: one total under the heading, and a number under an icon only when that platform has 100+.
    return '<section class="ffh" aria-label="This flat on social media"><h2>Jahan dekhoge, mujhe hi paoge.</h2><p>Yeh ghar har jagah hai. Tap karo, wahin milega.</p><p class="ffh-seen" hidden></p><div class="ffh-row">' +
      links.map(function (k) { return '<a data-p="' + k[0] + '" class="ffh-ic" href="' + esc(soc[k[0]]) + '" target="_blank" rel="noopener" aria-label="' + esc("This flat on " + k[2]) + '" title="' + esc(k[2]) + '" style="--c:' + k[3] + '"><i class="fa-brands ' + k[1] + '" aria-hidden="true"></i></a>'; }).join("") +
      "</div></section>";
  }
  root.innerHTML =
    '<nav class="ffp-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>›</span><a href="' + esc(item.projectUrl) + '">' + esc(item.project) + '</a><span>›</span>' + esc(bhk + " BHK for " + (isLease ? "rent" : "sale")) + '</nav>' +
    '<div class="ffp-top"><div><span class="ffp-badge">' + (item.underConstruction ? 'Direct owner · under construction' : '✓ Verified by Family&amp;Flats' + (hasPhotos ? ' · real photos' : '')) + '</span><h1>' + esc(kind + " " + (isLease ? "for Rent" : "for Sale")) + '</h1><p class="ffp-proj">' + esc(item.project) + '</p><p class="ffp-loc">' + esc(item.location) + '</p></div>' + (item.story && (item.story.card || item.story.line) ? '<p class="ffp-voice side"><span class="ffp-voice-who">This flat says</span>“' + esc(item.story.card || item.story.line) + '”</p>' : "") + '</div>' +
    (!hasPhotos && item.underConstruction ? '<div class="ffp-nophoto' + (vid ? ' hasvid' : '') + '">' + (vid ? '<video class="ffp-ucvid" controls playsinline preload="none" controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture oncontextmenu="return false" poster="' + esc(vid.poster || "") + '" src="' + esc(vid.src) + '"></video>' : '') + '<div><b>Under construction</b><p>' + (vid ? 'A resale of a booking in a project still being built. Watch the video for this flat\'s details; flat photos come when the tower is ready. Ask us on WhatsApp for the floor plan, the payment plan and the possession details.' : 'A resale of a booking in a project still being built, so there are no flat photos yet. Ask us on WhatsApp for the floor plan, the payment plan and the possession details.') + '</p><a class="ffp-btn wa" href="' + esc(waUc) + '" target="_blank" rel="noopener">Ask for the floor plan on WhatsApp</a></div></div>' :
    !hasPhotos ? '<div class="ffp-nophoto"><div><b>Photos on request</b><p>This flat is checked by Family&amp;Flats. Ask us and we share current photos or a video of the actual flat on WhatsApp.</p><a class="ffp-btn wa" href="' + esc(waPhotos) + '" target="_blank" rel="noopener">Request photos on WhatsApp</a></div></div>' :
    '<div class="ffp-gal land' + (item.story ? ' voice' : '') + (vid ? ' hasvid' : '') + '"><div class="ffp-stage' + (item.photoFit === "whole" ? ' whole' : '') + '"><img id="ffp-main" alt="">' + (vid ? '<video id="ffp-video" playsinline preload="none" controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture oncontextmenu="return false" poster="' + esc(vid.poster || "") + '" hidden></video><button type="button" class="ffp-vstart" id="ffp-vstart" aria-label="Play the video of this flat" hidden><span class="ffp-vplay big" aria-hidden="true"></span></button><span class="ffp-vtag" id="ffp-vtag" hidden>Video</span><button type="button" class="ffp-vback" id="ffp-vback" aria-label="Back to the video of this flat" hidden><span aria-hidden="true">▶</span> Video</button>' : "") + ''+'<span class="ffp-acts"><button type="button" class="ffp-act" id="ffp-like" aria-label="Save this flat" aria-pressed="false"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 21s-7-4.4-9.3-9A5.4 5.4 0 0 1 12 6a5.4 5.4 0 0 1 9.3 6c-2.3 4.6-9.3 9-9.3 9z"/></svg></button><button type="button" class="ffp-act" id="ffp-share" aria-label="Share this flat"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg></button></span>'+'<button class="ffp-arrow prev" aria-label="Previous photo">‹</button><button class="ffp-arrow next" aria-label="Next photo">›</button><span class="ffp-cap" id="ffp-cap"></span><span class="ffp-count" id="ffp-count"></span></div>' +
    '<div class="ffp-thumbs">' + thumbsHtml() + '</div></div>') +
    socialBox() +
    '<div class="ffp-grid"><div>' +
      '<section class="ffp-sec"><h2>Key details</h2><dl class="ffp-facts">' + facts.map(function (f) { return '<div class="ffp-fact"><dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + '</dd></div>'; }).join("") + '</dl></section>' +
      '<section class="ffp-sec"><h2>About this flat</h2>' + String(item.description || "").split(/\n\s*\n/).map(function (para) { return '<p>' + esc(para) + '</p>'; }).join("") + '</section>' +
      ((item.highlights || []).length ? '<section class="ffp-sec"><h2>Highlights</h2><ul class="ffp-list">' + item.highlights.map(function (h) { return '<li>' + esc(h) + '</li>'; }).join("") + '</ul></section>' : "") +
      // 18 Nov 2026 (Arun): no "About these photos" note and nothing about photo editing on the website
      (others.length ? '<section class="ffp-sec"><h2>Other verified flats in ' + esc(item.project) + '</h2><div class="ffp-more">' + others.map(function (o) { return '<a class="ffp-mini" href="' + esc(o.detailUrl) + '"><div' + (o.image ? ' style="background-image:url(\'' + esc(o.image) + '\')"' : ' class="ffp-mini-none">Photos on request') + '</div><b>' + esc(num(o.bhk) + " BHK · " + o.size) + '</b><span>' + esc(String(o.price).replace(/^Rs\.?\s*/i, "₹")) + '</span></a>'; }).join("") + '</div></section>' : "") +
    '</div><aside class="ffp-side"><div class="ffp-box"><div class="ffp-lbl">' + (isLease ? "Monthly rent" : "Asking price") + '</div><div class="ffp-price">' + esc(priceText) + '</div>' + (psf ? '<p class="ffp-psf">' + esc(psf) + '</p>' : "") + '<p class="ffp-ref">Property ID: ' + esc(pid) + '</p>' +
      '<a class="ffp-btn wa" href="' + esc(wa) + '" target="_blank" rel="noopener">Enquire on WhatsApp</a>' + (WA_ONLY ? '<a class="ffp-btn ghost" href="' + esc("https://wa.me/" + PHONE + "?text=" + encodeURIComponent("Hi Family&Flats, please call me back about Property ID " + pid + " (" + bhk + " BHK, " + item.project + ").")) + '" target="_blank" rel="noopener">Call me back</a>' : '<a class="ffp-btn ghost" href="tel:+' + PHONE + '">Call Family&amp;Flats</a>') + '<a class="ffp-btn ghost" href="' + esc(item.projectUrl) + '">View all flats in this project</a>' +
      '<p class="ffp-trust">' + esc(item.priceNote || "") + ' Final price, availability and visit timing are confirmed with the owner side through Family&amp;Flats.</p></div></aside></div>' +
    '<div class="ffp-bar"><div><b>' + esc(priceText) + '</b><small>' + esc(bhk + " BHK · " + (size ? size.toLocaleString("en-IN") + " sq. ft." : "")) + '</small></div><a class="ffp-bar-wa" href="' + esc(wa) + '" target="_blank" rel="noopener" aria-label="Enquire on WhatsApp"><i class="fa-brands fa-whatsapp" aria-hidden="true"></i></a></div>' +
    '<div class="ffp-lb" id="ffp-lb" role="dialog" aria-modal="true" aria-label="Photo viewer"><button class="x" aria-label="Close photo viewer">×</button><button class="arrow prev" aria-label="Previous photo">‹</button><div class="ffp-lbfig"><img id="ffp-lbimg" alt=""><div class="ffp-lbvoice" id="ffp-lbvoice" hidden></div></div><div class="cap" id="ffp-lbcap"></div><button class="arrow next" aria-label="Next photo">›</button></div>';

  // T0179 client links (Arun 18 Nov 2026): opened as familyandflats.com/f/<Property ID>-<code>, the page tells
  // Family&Flats it was opened, how many photos were seen, whether the price came into view and whether Enquire or
  // Call was tapped. Only a random id kept in this browser is sent; never a name, number or contacts.
  // Client links: /f/<ref>-<code> and (T0200) /rent|buy/<flat>-<ref>-<code>. linkM[1] = Property ID, linkM[2] = code.
  try { if (typeof document !== "undefined" && document.querySelector) seenCounts(root); } catch (e) { /* prerender */ }
  // 16 Dec 2026 (Arun): every visit to a flat page is counted once per browser per day, with ?src= (st-<name> = that
  // person's WhatsApp Status link), for the owner dashboard. Only a random id made by this browser is sent.
  try {
    if (typeof navigator !== "undefined" && navigator.sendBeacon && !navigator.webdriver && item.id) {
      var vdev = "";
      try { vdev = localStorage.getItem("ff_dev") || ""; if (!vdev) { vdev = ((window.crypto && crypto.randomUUID) ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2)).replace(/[^A-Za-z0-9_-]/g, "").slice(0, 32); localStorage.setItem("ff_dev", vdev); } } catch (e) { vdev = ""; }
      var vsrc = ((location.search.match(/[?&]src=([a-z0-9-]{1,24})/i) || [])[1] || "").toLowerCase();
      if (vdev.length >= 8) navigator.sendBeacon("/api/integrations/page-visit", new Blob([JSON.stringify({ i: item.id, s: vsrc, d: vdev })], { type: "application/json" }));
    }
  } catch (e) { /* never break the page */ }
  var linkPath = (typeof location !== "undefined" && location.pathname) || "";
  var linkM = linkPath.match(/^\/f\/(\d{5})-([a-z0-9]{4,8})\/?$/) || linkPath.match(/^\/(?:rent|buy)\/[a-z0-9-]+-(\d{5})-([a-z0-9]{4,8})\/?$/) || [];
  var track = function () {};
  if (linkM[1] && linkM[1] === String(item.ref || "")) {
    var dev = "";
    try {
      dev = localStorage.getItem("ff_dev") || "";
      if (!dev) { dev = ((window.crypto && crypto.randomUUID) ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2)).replace(/[^A-Za-z0-9_-]/g, "").slice(0, 32); localStorage.setItem("ff_dev", dev); }
    } catch (e) { dev = "tmp" + Math.random().toString(36).slice(2, 14); }
    track = function (k, n, t, v) {
      var body = JSON.stringify({ c: linkM[2], r: linkM[1], d: dev, k: k, n: n, t: t, v: v });
      try {
        if (!(navigator.sendBeacon && navigator.sendBeacon("/api/integrations/link-event", new Blob([body], { type: "application/json" }))))
          fetch("/api/integrations/link-event", { method: "POST", headers: { "Content-Type": "application/json" }, body: body, keepalive: true });
      } catch (e) {}
    };
    track("open");
    var priceEl = root.querySelector(".ffp-price");
    if (priceEl && "IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) { track("price"); io.disconnect(); } }, { threshold: 0.6 });
      io.observe(priceEl);
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a.ffp-btn.wa, .ffp-bar a, a[href^='tel:']");
      if (a) track("enquire", null, null, /^tel:/.test(a.getAttribute("href") || "") ? "call" : "whatsapp");
    }, true);
  }
  var seenPhotos = {}, seenCount = 0, sentCount = 0, photoTimer = null;
  function notePhoto(n) {
    if (!seenPhotos[n]) { seenPhotos[n] = 1; seenCount++; }
    if (!linkM[1]) return;   // only client links report photos
    if (seenCount > sentCount) { clearTimeout(photoTimer); photoTimer = setTimeout(function () { sentCount = seenCount; track("photo", seenCount, gallery.length); }, 1500); }
  }

  // T0190 (Arun 18 Nov 2026, design D): "More <n> BHK homes for <rent|sale> in <society>" and "Similar <n> BHK homes
  // nearby". Our own verified flats first (photo, Property ID, View flat), then agent listings (a project photo marked
  // "Project photo", never presented as the flat; Enquire names the listing code). Closest in price to this flat first.
  if (typeof location !== "undefined" && typeof document.createElement === "function") (function () {
    var GCE = /golf course extension/i;
    var range = function (a, b, n) { var o = []; for (var i = a; i <= b; i++) o.push(n(i)); return o; };
    var PROJ = {
      "ireo-skyon": { name: "IREO Skyon", ads: "/assets/data/agent-ads-ireo-skyon.js", url: "/projects/ireo-skyon/", pics: range(1, 15, function (i) { return "/projects/ireo-skyon/images/ff-sky-ov-" + (i < 10 ? "0" : "") + i + "-800.jpg"; }) },
      "ireovictoryvalley": { name: "IREO Victory Valley", ads: "/assets/data/agent-ads.js", url: "/projects/ireo-victory-valley/", pics: ["01-sm", "03-800", "04-800", "06-800", "12-600", "05", "10", "20", "43", "24", "25", "34"].map(function (n) { return "/projects/ireovictoryvalley/images/ff-vv-ov-" + n + ".jpg"; }) },
      "conscienthineselevate": { name: "Conscient Hines Elevate", ads: "/assets/data/agent-ads-conscienthineselevate.js", url: "/projects/conscienthineselevate/", pics: ["banner-800", "club-view-800", "elevate", "gallery-1", "gallery-2"].map(function (n) { return "/projects/conscienthineselevate/images/" + n + ".jpg"; }) }
    };
    var slugOf = function (i) { return i.projectSlug === "ireo-victory-valley" ? "ireovictoryvalley" : i.projectSlug; };
    var mySlug = slugOf(item), word = isLease ? "rent" : "sale";
    var priceOf = function (x) { return x.price ? +x.price : (x.refRange ? (x.refRange[0] + x.refRange[1]) / 2 : 0); };
    var myPrice = priceOf({ price: isLease ? num(item.price) : (cr || 0) });
    var money = function (v) { if (!v) return ""; if (isLease) return v >= 1000 ? "₹" + Math.round(v).toLocaleString("en-IN") : "₹" + v; return "₹" + (v / 1e7).toFixed(2).replace(/\.00$/, "") + " Cr"; };
    var k = function (v) { return isLease ? Math.round(v / 1000) + "k" : (v / 1e7).toFixed(2).replace(/\.?0+$/, "") + " Cr"; };
    var adPrice = function (x) { return x.price ? money(+x.price) : x.refRange ? "₹" + k(x.refRange[0]) + "–" + k(x.refRange[1]) : "On request"; };
    var near = function (a, b) { return Math.abs(priceOf(a) - myPrice) - Math.abs(priceOf(b) - myPrice); };
    var ourFlats = all.filter(function (i, idx) { return i && i.id !== item.id && /verified/i.test(i.status || "") && i.type === item.type && num(i.bhk) === bhk && i.detailUrl && all.indexOf(i) === idx; });
    var ourPrice = function (i) { var n = num(i.price); return /cr/i.test(i.price || "") ? n * 1e7 : n; };
    var ourSame = ourFlats.filter(function (i) { return slugOf(i) === mySlug; }).sort(function (a, b) { return Math.abs(ourPrice(a) - myPrice) - Math.abs(ourPrice(b) - myPrice); });
    var ourNear = ourFlats.filter(function (i) { return slugOf(i) !== mySlug && GCE.test(i.location || "") && GCE.test(item.location || ""); }).sort(function (a, b) { return Math.abs(ourPrice(a) - myPrice) - Math.abs(ourPrice(b) - myPrice); });
    var dayWord = function (d) { var t = new Date(d); return isNaN(t) ? "" : "Listed " + t.getDate() + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][t.getMonth()]; };
    var ourCard = function (o) {
      var img = (o.gallery && o.gallery[0]) || o.image || "";
      // 30 Nov 2026 (Arun): "Available From 1 Dec 2026" was cut on tablets; the card chip says "From 1 Dec 2026"
      var feats = [o.furnishing, o.availability && String(o.availability).replace(/^available from\s+/i, "From ")].filter(Boolean).slice(0, 2);
      return '<a class="ffx-card ffx-ours" href="' + esc(o.detailUrl) + '">' + (img ? '<span class="ffx-img"><img src="' + esc(img) + '" alt="" loading="lazy"></span>' : '<span class="ffx-img ffx-none">Photos on request</span>') +
        '<span class="ffx-badge ok">' + (slugOf(o) === mySlug ? "Verified" : esc((PROJ[slugOf(o)] || { name: o.project }).name.replace(/^IREO\s+/, "")) + " · Verified") + (o.photoCount ? " · " + o.photoCount + " photos" : "") + '</span>' +
        '<b class="ffx-price">' + esc(String(o.price || "").replace(/^Rs\.?\s*/i, "₹").replace(/\/month/, "")) + (isLease ? '<small> /month</small>' : "") + '</b>' +
        '<span class="ffx-chips">' + feats.map(function (f) { return '<i>' + esc(f) + '</i>'; }).join("") + '</span>' +
        '<span class="ffx-id">Property ID ' + esc(o.ref || o.id) + '</span><span class="ffx-btn">View flat</span></a>';
    };
    // T0192 (Arun 18 Nov 2026 14:07, design B): agent listings are grouped by furnishing, one card per group
    // with the rent range and an "N options" badge; per society in the nearby section.
    var FURN = ["Fully furnished", "Semi-furnished", "Unfurnished", "Furnishing not stated"];
    var furnOf = function (x) { var t = (x.tags || []).join("|"); return /fully/i.test(t) ? FURN[0] : /semi/i.test(t) ? FURN[1] : /unfurn/i.test(t) ? FURN[2] : FURN[3]; };
    var monthWord = function (d) { var t = new Date(d); return isNaN(t) ? "" : t.getDate() + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][t.getMonth()]; };
    var groupAds = function (list, slug) {
      var g = {};
      list.forEach(function (x) { var f = furnOf(x); (g[f] = g[f] || []).push(x); });
      return FURN.filter(function (f) { return g[f]; }).map(function (f) { return { slug: slug, furn: f, l: g[f] }; });
    };
    var groupRange = function (l) {
      var P = l.map(priceOf).filter(Boolean); if (!P.length) return "On request";
      var lo = Math.min.apply(null, P), hi = Math.max.apply(null, P);
      return lo === hi ? "₹" + k(lo).replace("k", "K") : "₹" + k(lo).replace(/k$/, "K").replace(/ Cr$/, "") + "–" + k(hi).replace("k", "K");
    };
    var groupCard = function (gr, n) {
      var P = PROJ[gr.slug], pic = P.pics[n % P.pics.length], l = gr.l, cnt = l.length;
      var range = groupRange(l), latest = l.map(function (x) { return x.advertisedOn || ""; }).sort().pop();
      var sizes = l.map(function (x) { return +x.size || 0; }).filter(Boolean);
      var chips = [P.name.replace(/^(IREO|Conscient Hines)\s+/, "")];
      if (sizes.length) { var a = Math.min.apply(null, sizes), b = Math.max.apply(null, sizes); chips.push((a === b ? a.toLocaleString("en-IN") : a.toLocaleString("en-IN") + "–" + b.toLocaleString("en-IN")) + " sq ft"); } else chips.push("Agent listings");
      var href = P.url + "?for=" + (isLease ? "rent" : "buy") + "&bhk=" + bhk + "#vv-inventory";
      return '<a class="ffx-card ffx-group" href="' + esc(href) + '"><span class="ffx-img"><img src="' + esc(pic) + '" alt="' + esc(P.name) + ' project photo" loading="lazy"><em>Project photo</em></span>' +
        '<span class="ffx-brow"><span class="ffx-badge ag">' + esc(gr.furn) + '</span><span class="ffx-count">' + cnt + (cnt === 1 ? " option" : " options") + '</span></span>' +
        '<b class="ffx-price">' + esc(range) + (range !== "On request" && isLease ? '<small> /month</small>' : "") + '</b>' +
        '<span class="ffx-chips">' + chips.map(function (f) { return '<i>' + esc(f) + '</i>'; }).join("") + '</span>' +
        '<span class="ffx-id">' + (cnt === 1 ? (latest ? "Listed " + esc(monthWord(latest)) + " · agent's ad" : "Agent's ad") : (latest ? "Newest " + esc(monthWord(latest)) + " · " : "") + "some may repeat") + '</span>' +
        '<span class="ffx-btn">' + (cnt === 1 ? "See this option" : "See " + cnt + " options") + '</span></a>';
    };
    var loadAds = function (slug, done) {
      var P = PROJ[slug]; if (!P) return done([]);
      if (P.list) return done(P.list);
      var prev = window.FF_AGENT_ADS; window.FF_AGENT_ADS = undefined;
      var s = document.createElement("script"); s.src = P.ads;
      s.onload = function () { P.list = (window.FF_AGENT_ADS || []).slice(); window.FF_AGENT_ADS = prev; done(P.list); };
      s.onerror = function () { window.FF_AGENT_ADS = prev; done([]); };
      document.head.appendChild(s);
    };
    var fits = function (x) { return x && x.type === item.type && +x.bhk === bhk; };
    var nearSlugs = GCE.test(item.location || "") ? Object.keys(PROJ).filter(function (s2) { return s2 !== mySlug; }) : [];
    var host = document.createElement("div"); host.className = "ffx"; host.id = "ffx-more";
    var grid = root.querySelector(".ffp-grid"); if (!grid) return;
    grid.parentNode.insertBefore(host, grid.nextSibling);
    // T0194 (Arun 18 Nov 2026 14:44/15:02): the heading itself is the See-all link; no link under the cards.
    // T0191 (Arun 18 Nov 2026 13:48): 4 cards at a time, no scrollbar, ‹ › buttons; "See all" opens the rent/buy
    // page with the filter already set (2 BHK, and the society for the first section).
    var MAX = 12;
    var section = function (title, cards, seeAll, seeHref) {
      if (!cards.length) return "";
      return '<section class="ffx-sec"><div class="ffx-head"><h2>' + (seeAll ? '<a class="ffx-hlink" href="' + esc(seeHref) + '">' + esc(seeAll) + '\u00A0→</a>' : esc(title)) + '</h2><span class="ffx-nav">' +
        '<button type="button" class="ffx-arw" data-dir="-1" aria-label="Previous homes">&#8249;</button>' +
        '<button type="button" class="ffx-arw" data-dir="1" aria-label="Next homes">&#8250;</button></span></div>' +
        '<div class="ffx-row">' + cards.join("") + '</div>' + (/ffx-group/.test(cards.join("")) ? '<p class="ffx-note">Agent listings are ads from other agents and the same flat is often advertised by more than one agent.</p>' : "") + '</section>';
    };
    var listPage = isLease ? "/lease.html" : "/sale.html";
    var filterSlug = function (s3) { return s3 === "ireovictoryvalley" ? "ireo-victory-valley" : s3; };
    var arrows = function () {
      Array.prototype.forEach.call(host.querySelectorAll(".ffx-sec"), function (sec) {
        var row = sec.querySelector(".ffx-row"), b = sec.querySelectorAll(".ffx-arw");
        var upd = function () {
          var max = row.scrollWidth - row.clientWidth;
          sec.classList.toggle("ffx-fits", max <= 2);
          b[0].disabled = row.scrollLeft <= 2; b[1].disabled = row.scrollLeft >= max - 2;
        };
        if (!row._ffx) { row._ffx = 1; row.addEventListener("scroll", function () { clearTimeout(row._t); row._t = setTimeout(upd, 80); }, { passive: true }); }
        Array.prototype.forEach.call(b, function (btn) { btn.onclick = function () { row.scrollBy({ left: +btn.getAttribute("data-dir") * (row.clientWidth + 14), behavior: "smooth" }); }; });
        upd();
      });
    };
    if (window.addEventListener) window.addEventListener("resize", function () { arrows(); });
    var out = { same: "", near: "" };
    var paint = function () { host.innerHTML = out.same + out.near; Array.prototype.slice.call(host.querySelectorAll(".ffx-note"), 1).forEach(function (n) { n.parentNode.removeChild(n); }); arrows(); };
    loadAds(mySlug, function (list) {
      var ads = list.filter(fits).sort(near);
      var cards = ourSame.slice(0, MAX).map(ourCard).concat(groupAds(ads, mySlug).map(groupCard));
      var total = ourSame.length + ads.length;
      out.same = section("More " + bhk + " BHK homes for " + word + " in " + item.project, cards,
        "See all " + bhk + " BHK homes for " + word + " in " + item.project + " (" + total + ")", listPage + "?project=" + encodeURIComponent(filterSlug(mySlug)) + "&bhk=" + bhk + "bhk");
      paint();
      var pending = nearSlugs.length, nearAds = [];
      var finish = function () {
        var groups2 = [];
        nearSlugs.forEach(function (s3) { groups2 = groups2.concat(groupAds(nearAds.filter(function (o) { return o.slug === s3; }).map(function (o) { return o.x; }), s3)); });
        groups2.sort(function (a, b) { return b.l.length - a.l.length; });
        var c2 = ourNear.slice(0, MAX).map(ourCard).concat(groups2.map(function (g2, i) { return groupCard(g2, i + 3); }));
        out.near = section("Similar " + bhk + " BHK homes nearby", c2, "See all " + bhk + " BHK homes for " + word, listPage + "?bhk=" + bhk + "bhk");
        paint();
      };
      if (!pending) return finish();
      nearSlugs.forEach(function (s2) { loadAds(s2, function (l2) { l2.filter(fits).forEach(function (x) { nearAds.push({ x: x, slug: s2 }); }); if (--pending === 0) finish(); }); });
    });
  })();

  if (!hasPhotos) return;   // no slider or photo viewer to wire up
  var cur = 0, main = document.getElementById("ffp-main"), lb = document.getElementById("ffp-lb"), lbimg = document.getElementById("ffp-lbimg"), opener = null;
  function alt(n) { return (caps[n] ? caps[n] + " – " : "") + bhk + " BHK flat in " + item.project + ", photo " + (n + 1) + " of " + gallery.length; }
  var vbox = document.getElementById("ffp-video"), vtag = document.getElementById("ffp-vtag"), vstart = document.getElementById("ffp-vstart"), vback = document.getElementById("ffp-vback");
  if (vbox) {
    // 1 Dec 2026 19:34 (a client: "there are 2 play buttons"): before playing and when paused only our play button
    // shows; the browser's own controls (with their play button) appear only while the video plays.
    vbox.addEventListener("play", function () { vstart.hidden = true; vbox.controls = true; });
    vbox.addEventListener("pause", function () { if (!vbox.ended && document.fullscreenElement !== vbox) { vbox.controls = false; vstart.hidden = false; } });
    vbox.addEventListener("ended", function () { vbox.controls = false; vstart.hidden = false; });
  }
  function show(n) {
    // 1 Dec 2026 18:38 (Arun): "keep left only for video and right only for photos": with a video, the big box on the
    // left is the video alone; the photos (right) move only in the full-screen viewer.
    if (n < 0 && vid) return showVideo();
    var yt0 = root.querySelector(".ffp-yt"); if (yt0) yt0.remove();
    cur = (n % gallery.length + gallery.length) % gallery.length;
    if (vid) { photoOnly(); return; }
    if (false) {   // the video
      main.hidden = true; vbox.hidden = false; main.parentNode.classList.add("isvid"); vtag.hidden = false; vstart.hidden = !vbox.paused; vback.hidden = true;
      if (!vbox.getAttribute("src")) vbox.setAttribute("src", vid.src);
      document.getElementById("ffp-count").style.display = "none";
      document.getElementById("ffp-cap").style.display = "none";
      Array.prototype.forEach.call(root.querySelectorAll(".ffp-thumb"), function (t) { var on = t.dataset.n === "-1"; t.classList.toggle("on", on); if (on) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current"); });
      var st = main.parentNode; if (st && st.style && st.style.setProperty) st.style.setProperty("--ffp-bg", "url(\"" + (vid.poster || gallery[0]) + "\")");
      return;
    }
    if (vbox) { vbox.hidden = true; if (vbox.pause) vbox.pause(); main.parentNode.classList.remove("isvid"); vtag.hidden = true; vstart.hidden = true; vback.hidden = false; document.getElementById("ffp-count").style.display = ""; }
    main.hidden = false;
    notePhoto(cur);
    main.src = gallery[cur]; main.alt = alt(cur); lbimg.src = gallery[cur]; lbimg.alt = alt(cur);
    // 19 Nov 2026 (Arun): every flat page uses the wide Princeton gallery; an upright photo is shown whole on a soft blurred copy of itself
    var stage = main.parentNode; if (stage && stage.style && stage.style.setProperty) stage.style.setProperty("--ffp-bg", "url(\"" + gallery[cur] + "\")");
    // 30 Nov 2026 (Arun): in the full-screen viewer too, the flat's line sits on the photo in the Instagram style
    var lbv = document.getElementById("ffp-lbvoice"), vlab = item.story && item.story.labels ? item.story.labels[cur] : "";
    if (item.story && caps[cur]) {
      lbv.innerHTML = (vlab ? '<span class="pill">' + esc(vlab) + "</span>" : "") + esc(caps[cur]); lbv.hidden = false;
      document.getElementById("ffp-lbcap").textContent = (cur + 1) + " / " + gallery.length;
    } else {
      lbv.hidden = true;
      document.getElementById("ffp-lbcap").textContent = (caps[cur] ? caps[cur] + "  \u00B7  " : "") + (cur + 1) + " / " + gallery.length;
    }
    document.getElementById("ffp-count").textContent = (cur + 1) + " / " + gallery.length;
    var cap = document.getElementById("ffp-cap"), lab = item.story && item.story.labels ? item.story.labels[cur] : "";
    if (lab && caps[cur]) { cap.innerHTML = '<span class="pill">' + esc(lab) + "</span>" + esc(caps[cur]); } else { cap.textContent = caps[cur] || ""; }
    cap.style.display = caps[cur] ? "" : "none";
    Array.prototype.forEach.call(root.querySelectorAll(".ffp-thumb"), function (t) { var i = +t.dataset.n; t.classList.toggle("on", i === cur); if (i === cur) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current"); });
    var on = root.querySelector(".ffp-thumb.on"); if (on && on.scrollIntoView) on.scrollIntoView({ block: "nearest", inline: "center" });
  }
  function showVideo() {
    main.hidden = true; vbox.hidden = false; main.parentNode.classList.add("isvid"); vtag.hidden = false; vstart.hidden = !vbox.paused; vback.hidden = true;
    if (!vbox.getAttribute("src")) vbox.setAttribute("src", vid.src);
    document.getElementById("ffp-count").style.display = "none";
    document.getElementById("ffp-cap").style.display = "none";
    var st = main.parentNode; if (st && st.style && st.style.setProperty) st.style.setProperty("--ffp-bg", "url(\"" + (vid.poster || gallery[0]) + "\")");
  }
  function photoOnly() {
    notePhoto(cur);
    lbimg.src = gallery[cur]; lbimg.alt = alt(cur);
    var lbv = document.getElementById("ffp-lbvoice"), vlab = item.story && item.story.labels ? item.story.labels[cur] : "";
    if (item.story && caps[cur]) { lbv.innerHTML = (vlab ? '<span class="pill">' + esc(vlab) + "</span>" : "") + esc(caps[cur]); lbv.hidden = false; document.getElementById("ffp-lbcap").textContent = (cur + 1) + " / " + gallery.length; }
    else { lbv.hidden = true; document.getElementById("ffp-lbcap").textContent = (caps[cur] ? caps[cur] + "  \u00B7  " : "") + (cur + 1) + " / " + gallery.length; }
  }
  function openLb() { if (vbox && vbox.pause) vbox.pause(); opener = document.activeElement; lb.classList.add("on"); lb.querySelector(".x").focus(); }
  function closeLb() { lb.classList.remove("on"); if (opener && opener.focus) opener.focus(); }
  root.addEventListener("click", function (e) {
    var t = e.target.closest("button, #ffp-main"); if (!t) return;
    if (t.classList.contains("ffs-vid")) {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + t.getAttribute("data-yt") + "?autoplay=1&playsinline=1&rel=0";
      f.title = "Video of this flat"; f.allow = "autoplay; encrypted-media; picture-in-picture"; f.allowFullscreen = true; f.className = "ffs-frame";
      t.replaceWith(f); return;
    }
    if (t.id === "ffp-vback") { show(-1); var pr1 = vbox.play(); if (pr1 && pr1.catch) pr1.catch(function () {}); return; }
    if (t.id === "ffp-vstart") { if (!vbox.getAttribute("src")) vbox.setAttribute("src", vid.src); var pr0 = vbox.play(); if (pr0 && pr0.catch) pr0.catch(function () {}); return; }
    if (t.classList.contains("prev")) show(cur - 1);
    else if (t.classList.contains("next")) show(cur + 1);
    else if (t.classList.contains("ffp-thumb") || t.classList.contains("ffp-plus")) { show(+t.dataset.n); if (cur >= 0) openLb(); }
    else if (t.id === "ffp-main") openLb();
    else if (t.classList.contains("x")) closeLb();
  });
  lb.addEventListener("click", function (e) { if (e.target === lb) closeLb(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && lb.classList.contains("on")) closeLb();
    else if (e.key === "ArrowLeft" && (!vid || lb.classList.contains("on"))) show(cur - 1);
    else if (e.key === "ArrowRight" && (!vid || lb.classList.contains("on"))) show(cur + 1);
  });
  // 19 Nov 2026 (Arun): a flat whose photos come from a low-quality video has photoFit "whole": each photo is shown whole
  // at its own size on a plain background, never enlarged to fill the box.
  // 30 Nov 2026 (Arun, design C): a flat whose first photo is upright gets the upright gallery: a tall 3:4 photo
  // with all photos in a grid beside it on a computer, and a tall 3:4 box on a phone (no zoomed-in crop).
  var galBox = root.querySelector(".ffp-gal"), galSet = false;
  main.addEventListener("load", function () {
    var tall = main.naturalHeight > main.naturalWidth * 1.05;
    main.parentNode.classList.toggle("tall", tall);
    // 12 Dec 2026 (Arun 15:05 "Skyon is still old styled, Corridors is the new style"): every flat with a video gets the
    // same layout as Corridors, the upright video on the left and the photos beside it, whatever shape the first photo is.
    if (!galSet && galBox) { galSet = true; galBox.classList.toggle("up", tall || !!vid); }
  });
  main.src = gallery[0];   // the first photo still decides the tall or wide gallery
  if (vid) { cur = 0; photoOnly(); showVideo(); } else show(0);
  // 3 Dec 2026 (Arun "why Video and Photos are not clickable"): the card's Video badge opens this page at the video,
  // the Photos badge opens the full-screen photo viewer at the first photo.
  var want = typeof location !== "undefined" ? String(location.hash || "").replace("#", "") : "";
  if (want === "video" || want === "photos") {
    if (galBox && galBox.scrollIntoView) galBox.scrollIntoView({ block: "start" });
    if (want === "video" && vid && vbox) { var pv = vbox.play(); if (pv && pv.catch) pv.catch(function () {}); }
    if (want === "photos") { cur = 0; if (vid) photoOnly(); else show(0); openLb(); }
    // 3 Dec 2026 (Arun "why video link is not working"): a flat with only a YouTube video (no video file on our site)
    // plays that YouTube video in the big photo box; the arrows go back to the photos.
    var ytm = String((item.social || {}).youtube || "").match(/(?:shorts\/|youtu\.be\/|[?&]v=|embed\/)([\w-]{6,})/);
    var stage = root.querySelector(".ffp-stage");
    if (want === "video" && !vid && ytm && stage) {
      var yf = document.createElement("iframe");
      yf.src = "https://www.youtube-nocookie.com/embed/" + ytm[1] + "?autoplay=1&playsinline=1&rel=0";
      yf.title = "Video of this flat"; yf.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen"; yf.allowFullscreen = true; yf.className = "ffp-yt";
      stage.appendChild(yf);
    }
  }
})();

// 12 Dec 2026 (Arun): modern actions on the flat's photos/video instead of the browser's Download menu: ♡ save (kept on
// this phone) and Share (the phone's own share sheet, else WhatsApp with the link).
(function () {
  function wire() {
    var like = document.getElementById("ffp-like"), share = document.getElementById("ffp-share");
    if (!like || like.dataset.wired) return !!like;
    like.dataset.wired = "1";
    var key = "ff_hearts", id = location.pathname;
    function get() { try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch (e) { return []; } }
    function show() { var on = get().indexOf(id) > -1; like.setAttribute("aria-pressed", on ? "true" : "false"); like.classList.toggle("on", on); }
    like.addEventListener("click", function (e) {
      e.stopPropagation();
      var l = get(), i = l.indexOf(id);
      if (i > -1) l.splice(i, 1); else l.push(id);
      try { localStorage.setItem(key, JSON.stringify(l.slice(-100))); } catch (er) {}
      show();
    });
    show();
    share.addEventListener("click", function (e) {
      e.stopPropagation();
      var url = location.origin + location.pathname, t = document.title.replace(/\s*\|.*$/, "");
      if (navigator.share) { navigator.share({ title: t, text: t, url: url }).catch(function () {}); return; }
      window.open("https://wa.me/?text=" + encodeURIComponent(t + " " + url), "_blank", "noopener");
    });
    return true;
  }
  try { if (typeof document === "undefined" || !document.getElementById || typeof setInterval !== "function" || typeof location === "undefined" || !location.pathname) return; } catch (e) { return; }
  var n = 0, t = setInterval(function () { if (wire() || ++n > 40) clearInterval(t); }, 250);
})();
