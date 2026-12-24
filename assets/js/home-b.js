/* Family&Flats home page (design B): search, and verified homes built live from listings.js */
(function () {
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function num(s) { var m = String(s || "").replace(/,/g, "").match(/(\d+(?:\.\d+)?)/); return m ? +m[1] : 0; }

  // search: a project name opens its page (Victory Valley + home type opens that BHK page),
  // "Golf Course Extension" or "Sector NN" opens the area page, anything else the sale or rent list.
  var mode = "buy";
  function seg(group, btn) { $$("button", group).forEach(function (b) { var on = b === btn; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false"); }); }
  var PROJECTS = [["IREO Grand Arch", "/projects/ireo-grand-arch/"], ["Conscient Hines Elevate", "/projects/conscient-hines-elevate/"], ["Mahindra Luminare", "/projects/mahindra-luminare/"], ["Paras Floret", "/projects/paras-floret/"], ["TATA Raisina Residency", "/projects/tata-raisina-residency/"], ["IREO Skyon", "/projects/ireo-skyon/"], ["Pioneer Park", "/projects/pioneer-park/"], ["Puri The Aravallis", "/projects/puri-the-aravallis/"], ["SmartWorld Orchard", "/projects/smart-world-orchard/"], ["Conscient Elevate Reserve", "/projects/conscient-elevate-reserve/"], ["Conscient Heritage One", "/projects/conscient-heritage-one/"], ["Emaar Amaris", "/projects/emaar-amaris/"], ["Emaar DigiHomes", "/projects/emaar-digi-homes/"], ["Emaar Urban Oasis", "/projects/emaar-urban-oasis/"], ["Pioneer Araya", "/projects/pioneer-araya/"], ["Pioneer Presidia", "/projects/pioneer-presidia/"], ["Adani Samsara Ivana", "/projects/adani-samsara-ivana/"], ["DLF The Arbour", "/projects/dlf-the-arbour/"], ["Anant Raj Estate", "/projects/anant-raj-estate/"], ["Birla Navya", "/projects/birla-navya/"], ["Birla Navya Avik", "/projects/birla-navya-avik/"], ["Laburnum Victory Floors", "/projects/laburnum-victory-floors/"], ["Silverglades Legacy", "/projects/silverglades-legacy/"], ["TARC Ishva", "/projects/tarc-ishva/"], ["M3M Altitude", "/projects/m3m-altitude/"], ["M3M Golf Estate", "/projects/m3m-golf-estate/"], ["M3M Heights", "/projects/m3m-heights/"], ["M3M Latitude", "/projects/m3m-latitude/"], ["Trump Towers", "/projects/trump-towers/"], ["Emaar MGF Marbella", "/projects/emaar-mgf-marbella/"], ["Emaar MGF Palm Terraces Select", "/projects/emaar-mgf-palm-terraces-select/"], ["Emaar MGF The Palm Drive", "/projects/emaar-mgf-the-palm-drive/"], ["IREO Uptown", "/projects/ireo-uptown/"], ["SmartWorld Sky Arc", "/projects/smart-world-sky-arc/"], ["SmartWorld The Edition", "/projects/smart-world-the-edition/"], ["IREO Victory Valley", "/projects/ireo-victory-valley/"], ["M3M Merlin", "/projects/m3m-merlin/"]];
  var VV_PAGES = { buy: ["2", "3", "4", "penthouse"], lease: ["2", "3", "4", "5", "penthouse"] };
  var SECTORS = ["58", "59", "60", "61", "62", "63", "63a", "65", "66", "67"];
  function norm(t) { return String(t || "").toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, " ").trim(); }
  function findProject(q) {
    var words = norm(q).split(" ").filter(function (w) { return w && !/^(the|in|at|flat|flats|for|sale|rent|bhk|gurgaon|gurugram)$/.test(w); });
    if (!words.length) return null;
    var hits = PROJECTS.filter(function (pr) {
      var n = " " + norm(pr[0]) + " ";
      return words.every(function (w) { return n.indexOf(" " + w) >= 0; });
    });
    return hits.length === 1 ? hits[0] : hits.length ? "many" : null;
  }
  function destination(q, bhk) {
    var n = norm(q), want = bhk === "Penthouse" ? "penthouse" : (String(bhk).match(/\d/) || [""])[0];
    var word = mode === "lease" ? "rent" : "sale";
    if (mode !== "projects") {
      var sec = n.match(/sector\s*(\d+\s*a?)\b/);
      if (sec && SECTORS.indexOf(sec[1].replace(/\s/g, "")) >= 0) return "/locations/golf-course-extension-road-gurugram/#sector-" + sec[1].replace(/\s/g, "");
    }
    if (/golf course ext|gcer|extension road/.test(n)) return "/locations/golf-course-extension-road-gurugram/";
    var pr = findProject(q);
    if (pr === "many") return "/locations/golf-course-extension-road-gurugram/";   // e.g. "M3M" or "Emaar": show them all
    if (pr) {
      if (pr[1] === "/projects/ireo-victory-valley/" && mode !== "projects" && want && VV_PAGES[mode === "lease" ? "lease" : "buy"].indexOf(want) >= 0)
        return pr[1] + (want === "penthouse" ? "penthouse" : want + "-bhk") + "-for-" + word + "/";
      return pr[1];
    }
    if (mode === "projects") return "/projects.html";
    var url = mode === "lease" ? "/lease.html" : "/sale.html";
    return want && want !== "penthouse" ? url + "?bhk=" + want + "bhk" : url;
  }
  var form = $("#homeSearch");
  if (form) {
    $$(".hb-seg button", form).forEach(function (b) { b.addEventListener("click", function () { mode = b.getAttribute("data-mode"); seg(b.parentNode, b); }); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      location.href = destination(($("#homeQuery").value || "").trim(), $("#homeBhk").value);
    });
  }

  // verified homes
  var all = (window.FF_LISTINGS || []).filter(function (i) { return /verified/i.test(i.status || "") && i.detailUrl; });
  var grid = $("#hb-vgrid"), more = $("#hb-vall");
  function label(i) {
    var t = (i.bhk || "") + " " + (i.title || "");
    if (/penthouse/i.test(t)) return num(i.bhk) + " BHK " + (/duplex/i.test(t) ? "duplex " : "") + "penthouse";
    return num(i.bhk) + " BHK";
  }
  function price(i) {
    var t = String(i.price || ""), n = num(t);
    if (!n) return i.type === "Lease" ? "Rent on request" : "Price on request";
    if (/cr/i.test(t)) return "₹" + n.toFixed(2).replace(/\.00$/, "") + " Cr";
    return "₹" + Math.round(n).toLocaleString("en-IN") + (i.type === "Lease" ? "/month" : "");
  }
  // 30 Nov 2026 (Arun): each card shows the Google rating (whole business) and, when the flat has been posted,
  // a Video badge and small icons to its own social posts. The card is an <article>; one stretched link opens the
  // flat page, and the badge and icons are their own links on top of it (no link inside a link).
  var REV = window.FF_REVIEWS || null;
  var SOC = [["youtube", "fa-youtube", "YouTube"], ["instagram", "fa-instagram", "Instagram"], ["facebook", "fa-facebook", "Facebook"], ["x", "fa-x-twitter", "X"], ["threads", "fa-threads", "Threads"], ["telegram", "fa-telegram", "Telegram"], ["pinterest", "fa-pinterest", "Pinterest"], ["linkedin", "fa-linkedin", "LinkedIn"], ["bluesky", "fa-bluesky", "Bluesky"], ["tumblr", "fa-tumblr", "Tumblr"], ["google", "fa-google", "Google"]];
  function socialRow(i) {
    // 3 Dec 2026 (Arun "why Google is not showing on all the listings"): until a flat has its own Google post,
    // its Google icon opens our Google Business Profile (reviews and posts).
    var s = {}, src = i.social || {}; for (var k0 in src) s[k0] = src[k0]; if (!/^https:\/\//.test(s.google || "")) s.google = "https://www.google.com/maps/place/?q=place_id:ChIJb8AKtO0jDTkRE4GWvUA_n0I";
    var links = SOC.filter(function (k) { return /^https:\/\//.test(s[k[0]] || ""); });
    if (!links.length) return "";
    return '<div class="hb-soc" aria-label="This flat on social media">' + links.map(function (k) {
      return '<a href="' + esc(s[k[0]]) + '" target="_blank" rel="noopener" aria-label="' + esc(label(i) + " in " + i.project + " on " + k[2]) + '"><i class="fa-brands ' + k[1] + '" aria-hidden="true"></i></a>';
    }).join("") + "</div>";
  }
  // Rule (Arun 30 Nov 2026): the card shows ONE short line of the flat's voice at the very top (story.card, else the
  // first sentence of story.line), never more than one line.
  function cardLine(i) {
    var st = i.story || {}; if (st.card) return st.card;
    var m = String(st.line || "").match(/^[^.?!]+[.?!]/); return m ? m[0] : "";
  }
  // 17 Dec 2026 (Arun 10:41): the flat page's "Seen N times across our pages" line also on the home card (same numbers,
  // assets/data/social-stats.json; shown from 100 views, like the flat page).
  var STATS = null;
  function seenLine(i) {
    var st = STATS && STATS[i.id];
    if (!st || !(st.total >= 100)) return "";
    var v = st.total, t = v >= 100000 ? (v / 100000).toFixed(1).replace(/\.0$/, "") + "L" : v >= 1000 ? (v / 1000).toFixed(1).replace(/\.0$/, "") + "k" : Number(v).toLocaleString("en-IN");
    // 18 Dec 2026 (Arun 14:57 "build the weekly growth tag"): "+N this week" only from 20 up.
    return '<p class="hb-seen">Seen ' + esc(t) + " times across our pages" + (st.week >= 20 ? ' <span class="hb-week">+' + esc(Number(st.week).toLocaleString("en-IN")) + " this week</span>" : "") + "</p>";
  }
  function card(i) {
    var n = (i.gallery || [i.image]).filter(Boolean).length, size = num(i.size), name = label(i) + " in " + i.project;
    var vid = i.social && /^https:\/\//.test(i.social.youtube || "");
    return '<article class="hb-vcard"><a class="hb-vlink" href="' + esc(i.detailUrl) + '" aria-label="' + esc(name + ", " + price(i)) + '"></a>' +
      // 17 Dec 2026 (Arun 10:28 "video not showing on this card"): a flat with no photos but its own video (under
      // construction, e.g. SmartWorld Sky Arc 14267) plays that video in the card, muted, like the flat page does.
      '<div class="hb-vphoto' + (cardLine(i) ? " voice" : "") + '">' + (!i.image && i.video && i.video.src
        ? '<video src="' + esc(i.video.src) + '"' + (i.video.poster ? ' poster="' + esc(i.video.poster) + '"' : "") + ' muted autoplay loop playsinline preload="metadata" aria-label="' + esc("Video of " + name) + '"></video>'
        : '<img src="' + esc(i.image) + '" alt="' + esc(name) + '" loading="lazy">') +
      (cardLine(i) ? '<p class="hb-vline">' + esc(cardLine(i)) + "</p>" : "") +
      // 30 Nov 2026 (Arun): one row, in this order: Verified, Google reviews, Video, Photos
      '<div class="hb-vbadges"><span class="hb-badge">Verified</span>' +
      (REV ? '<a class="hb-rev" href="' + esc(REV.readUrl) + '" target="_blank" rel="noopener" aria-label="Family&amp;Flats Google rating ' + REV.rating.toFixed(1) + ' from ' + REV.count + ' reviews"><em aria-hidden="true">★</em>' + REV.rating.toFixed(1) + " <span>Google</span></a>" : "") +
      (vid ? '<a class="hb-vid" href="' + esc(i.detailUrl) + '#video" aria-label="Watch the video of ' + esc(name) + '"><span class="t">Video</span></a>' : "") +
      (n > 1 ? '<a class="hb-count" href="' + esc(i.detailUrl) + '#photos" aria-label="See all ' + n + ' photos of ' + esc(name) + '"><i class="fa-solid fa-camera" aria-hidden="true"></i>' + n + '<span class="t">photos</span></a>' : "") + "</div></div>" +
      '<div class="hb-vbody"><div class="hb-vprice">' + esc(price(i)) + "</div><h3>" + esc(label(i)) + (size ? " · " + esc(size.toLocaleString("en-IN")) + " sq ft" : "") + "</h3>" +
      "<p>" + esc([i.project, i.floor, i.furnishing].filter(Boolean).join(" · ")) + "</p>" + seenLine(i) + socialRow(i) + "</div></article>";
  }
  function draw(type) {
    if (!grid) return;
    // 12 Dec 2026 (Arun 14:22 "we had more flats like Luminare"): every verified home shows, newest first (up to 9).
    var refNo = function (i) { return parseInt(String(i.ref || i.id || "").replace(/\D/g, "").slice(-5), 10) || 0; };
    var list = all.filter(function (i) { return i.type === type; }).sort(function (a, b) { return refNo(b) - refNo(a); }).slice(0, 9);
    grid.innerHTML = list.length ? list.map(card).join("") : '<p class="hb-empty">New verified homes are added every week. <a href="https://wa.me/919319305800">Ask us on WhatsApp</a>.</p>';
    if (more) { more.href = type === "Lease" ? "/lease.html" : "/sale.html"; more.textContent = type === "Lease" ? "See all homes for rent" : "See all homes for sale"; }
    total = list.length; kind = type === "Lease" ? "for rent" : "for sale";
    grid.scrollLeft = 0; setTimeout(countNow, 50);
  }
  // 12 Dec 2026 (Arun 14:35 "visitors think there are only 3 flats"): the homes move slowly on their own, with a
  // counter ("5 homes for rent · 1–3") and left/right arrows; it pauses while the visitor points, touches or tabs in.
  var total = 0, kind = "", bar = null, cnt = null, prev = null, next = null, paused = false;
  function step() { var c = grid && grid.querySelector(".hb-vcard"); return c ? c.getBoundingClientRect().width + 20 : 300; }
  function perView() { return Math.max(1, Math.round(grid.clientWidth / step())); }
  function countNow() {
    if (!grid || !cnt) return;
    var first = Math.round(grid.scrollLeft / step()) + 1, last = Math.min(total, first + perView() - 1);
    cnt.textContent = total + (total === 1 ? " home " : " homes ") + kind + (total > perView() ? " · " + (last > first ? first + "–" + last : first) + " of " + total : "");
    var scrollable = total > perView();
    prev.hidden = next.hidden = !scrollable;
  }
  // The arrows never go grey: at the end "next" goes back to the first home, at the start "previous" goes to the last.
  function go(dir) {
    var atEnd = grid.scrollLeft + grid.clientWidth >= grid.scrollWidth - 4, atStart = grid.scrollLeft < 4;
    if (dir > 0 && atEnd) grid.scrollTo({ left: 0, behavior: "smooth" });
    else if (dir < 0 && atStart) grid.scrollTo({ left: grid.scrollWidth, behavior: "smooth" });
    else grid.scrollBy({ left: dir * step(), behavior: "smooth" });
  }
  if (grid) {
    bar = document.createElement("div"); bar.className = "hb-vbar";
    // 12 Dec 2026 15:12 (Arun "the arrows should be on the left/right of the cards"): round arrows sit on the cards' edges.
    bar.innerHTML = '<span class="hb-vcount" aria-live="polite"></span>';
    grid.parentNode.insertBefore(bar, grid);
    var wrap = document.createElement("div"); wrap.className = "hb-vwrap";
    grid.parentNode.insertBefore(wrap, grid); wrap.appendChild(grid);
    wrap.insertAdjacentHTML("beforeend", '<button type="button" class="hb-varrow prev" aria-label="Previous homes">&#8249;</button><button type="button" class="hb-varrow next" aria-label="Next homes">&#8250;</button>');
    cnt = bar.querySelector(".hb-vcount"); prev = wrap.querySelector(".hb-varrow.prev"); next = wrap.querySelector(".hb-varrow.next");
    prev.addEventListener("click", function () { go(-1); }); next.addEventListener("click", function () { go(1); });
    grid.addEventListener("scroll", function () { window.requestAnimationFrame(countNow); }, { passive: true });
    window.addEventListener("resize", countNow);
    ["mouseenter", "focusin", "touchstart"].forEach(function (e) { grid.addEventListener(e, function () { paused = true; }, { passive: true }); });
    ["mouseleave", "focusout"].forEach(function (e) { grid.addEventListener(e, function () { paused = false; }); });
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!still) setInterval(function () {
      if (paused || document.hidden || total <= perView()) return;
      if (grid.scrollLeft + grid.clientWidth >= grid.scrollWidth - 4) grid.scrollTo({ left: 0, behavior: "smooth" }); else go(1);
    }, 4500);
  }
  $$("[data-vtype]").forEach(function (b) { b.addEventListener("click", function () { seg(b.parentNode, b); draw(b.getAttribute("data-vtype")); }); });
  draw("Sale");
  if (window.fetch) fetch("/assets/data/social-stats.json", { cache: "no-cache" }).then(function (r) { return r.ok ? r.json() : null; }).then(function (all) {
    if (!all) return; STATS = all;
    // 18 Dec 2026: the episode's share box takes the evening robot's number when it has one ("S1E1").
    $$(".hb-series-share[data-ep]").forEach(function (sh) {
      var ep = all[sh.getAttribute("data-ep")];
      if (!ep || !(ep.total > Number(sh.getAttribute("data-seen") || 0))) return;
      var v = ep.total, t = v >= 100000 ? (v / 100000).toFixed(1).replace(/\.0$/, "") + "L" : v >= 1000 ? (v / 1000).toFixed(1).replace(/\.0$/, "") + "k" : Number(v).toLocaleString("en-IN");
      var ln = sh.querySelector(".hb-seen"); if (ln) ln.innerHTML = "Seen " + esc(t) + " times across our pages" + (ep.week >= 20 ? ' <span class="hb-week">+' + esc(Number(ep.week).toLocaleString("en-IN")) + " this week</span>" : "");
    });
    var on = $$("[data-vtype]").filter(function (b) { return b.classList.contains("on") || b.getAttribute("aria-pressed") === "true" || b.getAttribute("aria-selected") === "true"; })[0];
    draw(on ? on.getAttribute("data-vtype") : "Sale");
  }).catch(function () {});

  // 30 Nov 2026 (Arun): Google reviews section (real reviews from our Google Business Profile)
  var rv = document.getElementById("hb-reviews");
  if (rv && REV) {
    var stars = "★★★★★";
    rv.innerHTML = '<div class="hb-wrap"><div class="gr-box"><p class="hb-eyebrow">What our clients say on Google</p>' +
      '<div class="gr-head"><div><div class="gr-score"><span class="gr-num">' + REV.rating.toFixed(1) + '</span> <span class="gr-stars" aria-label="' + REV.rating.toFixed(1) + ' out of 5 stars">' + stars + "</span></div>" +
      '<div class="gr-sub">' + REV.count + " Google reviews · " + REV.five + " of them 5-star</div></div>" +
      '<div class="gr-act"><a class="p" href="' + esc(REV.readUrl) + '" target="_blank" rel="noopener">Read all reviews</a><a class="s" href="' + esc(REV.writeUrl) + '" target="_blank" rel="noopener">Write a review</a></div></div>' +
      '<div class="gr-list">' + REV.quotes.map(function (q) {
        return '<figure class="gr-card"><div class="st" aria-hidden="true">' + stars + "</div><blockquote>“" + esc(q.text) + "”</blockquote><figcaption><b>" + esc(q.name) + "</b><small>Google review · " + esc(q.when) + "</small></figcaption></figure>";
      }).join("") + "</div></div></div>";
    rv.hidden = false;
  }
})();
/* featured communities: rotate every 6 s, pause on hover/focus or the pause button; no autoplay for reduced motion */
(function () {
  var box = document.getElementById("hb-feature"); if (!box) return;
  var slides = [].slice.call(box.querySelectorAll(".hb-slide")), dots = [].slice.call(box.querySelectorAll(".hb-dots button"));
  var pauseBtn = box.querySelector(".hb-pause"), cur = 0, timer = null, hold = false, stopped = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  function show(n) {
    cur = (n + slides.length) % slides.length;
    slides.forEach(function (s, i) {
      var on = i === cur; s.classList.toggle("on", on);
      if (on) s.removeAttribute("aria-hidden"); else s.setAttribute("aria-hidden", "true");
      s.querySelectorAll(".hb-feature-copy a").forEach(function (a) { if (on) a.removeAttribute("tabindex"); else a.setAttribute("tabindex", "-1"); });
    });
    dots.forEach(function (d, i) { d.classList.toggle("on", i === cur); if (i === cur) d.setAttribute("aria-current", "true"); else d.removeAttribute("aria-current"); });
  }
  function tick() { clearTimeout(timer); if (!stopped && !hold && !document.hidden) timer = setTimeout(function () { show(cur + 1); tick(); }, 6000); }
  box.querySelectorAll(".hb-fbtn[data-dir]").forEach(function (b) { b.addEventListener("click", function () { show(cur + +b.getAttribute("data-dir")); tick(); }); });
  dots.forEach(function (d, i) { d.addEventListener("click", function () { show(i); tick(); }); });
  if (pauseBtn) {
    if (stopped) { pauseBtn.setAttribute("aria-pressed", "true"); pauseBtn.setAttribute("aria-label", "Play rotation"); pauseBtn.innerHTML = "&#9654;"; }
    pauseBtn.addEventListener("click", function () {
      stopped = !stopped; pauseBtn.setAttribute("aria-pressed", stopped ? "true" : "false");
      pauseBtn.setAttribute("aria-label", stopped ? "Play rotation" : "Pause rotation"); pauseBtn.innerHTML = stopped ? "&#9654;" : "&#10073;&#10073;"; tick();
    });
  }
  box.addEventListener("mouseenter", function () { hold = true; tick(); });
  box.addEventListener("mouseleave", function () { hold = false; tick(); });
  box.addEventListener("focusin", function () { hold = true; tick(); });
  box.addEventListener("focusout", function () { hold = false; tick(); });
  document.addEventListener("visibilitychange", tick);
  show(0); tick();
})();
