(function () {
  function loadStyleOnce(href, id) {
    if (id && document.getElementById(id)) return;
    var link = document.createElement("link");
    if (id) link.id = id;
    link.rel = "stylesheet";
    link.href = href;
    document.head.appendChild(link);
  }

  function appOriginForCurrentEnvironment() {
    var host = String(window.location.hostname || "").toLowerCase();
    var port = String(window.location.port || "");
    var isLocalWebsitePreview =
      (host === "localhost" || host === "127.0.0.1") &&
      port === "8091";

    return isLocalWebsitePreview
      ? "http://localhost:3000"
      : "";
  }

  function routeAppLinks(scope) {
    var appOrigin = appOriginForCurrentEnvironment();
    if (!appOrigin) return;

    var root = scope || document;
    root.querySelectorAll("a[href]").forEach(function (anchor) {
      var href = anchor.getAttribute("href") || "";
      if (
        href === "/login" ||
        href === "/account" ||
        href === "/post-property" ||
        href.indexOf("/post-property/") === 0 ||
        href === "/founder" ||
        href.indexOf("/founder/") === 0
      ) {
        anchor.setAttribute("href", appOrigin + href);
      }
    });
  }

  function initializeFinder(scope){var form=(scope||document).querySelector('#ff-header-finder');if(!form)return;form.noValidate=true;var transaction=form.elements.namedItem('transaction'),buttons=Array.from(form.querySelectorAll('[data-transaction]'));function choose(mode){transaction.value=mode;buttons.forEach(function(b){var active=b.dataset.transaction===mode;b.classList.toggle('is-active',active);b.setAttribute('aria-pressed',String(active));});}var params=new URLSearchParams(window.location.search);choose(params.get('transaction')==='rent'?'rent':'buy');var path=window.location.pathname.toLowerCase(),project=params.get('query')||(path.includes('mahindra-luminare')?'Mahindra Luminare':path.includes('ireo-victory-valley')?'IREO Victory Valley':'');if(project)form.elements.namedItem('query').value=project;buttons.forEach(function(b){b.addEventListener('click',function(){choose(b.dataset.transaction);});});form.addEventListener('submit',function(e){e.preventDefault();var name=String(form.elements.namedItem('query').value||'').trim();if(!name){var bk=String(form.elements.namedItem('bhk').value||'').replace(/\s+/g,'').toLowerCase();window.location.assign((transaction.value==='rent'?'/lease.html':'/sale.html')+(bk?'?bhk='+encodeURIComponent(bk):''));return;}var q=new URLSearchParams({transaction:transaction.value,query:name});['bhk','furnishing'].forEach(function(key){var value=String(form.elements.namedItem(key).value||'').trim();if(value)q.set(key,value);});window.location.assign('/search/?'+q.toString());});}
  function initHeaderInteractions(scope) {
    var root = scope || document;
    root.querySelectorAll(".ff-nav-dropdown-trigger").forEach(function (trigger) {
      trigger.addEventListener("click", function (event) {
        event.preventDefault();
        event.stopPropagation();
        var dropdown = trigger.closest(".ff-nav-dropdown");
        document.querySelectorAll(".ff-nav-dropdown.is-open").forEach(function (item) {
          if (item !== dropdown) item.classList.remove("is-open");
        });
        var isOpen = dropdown.classList.toggle("is-open");
        trigger.setAttribute("aria-expanded", isOpen ? "true" : "false");
      });
    });

    root.querySelectorAll(".ff-nav-dropdown-menu").forEach(function (menu) {
      menu.addEventListener("click", function (event) {
        event.stopPropagation();
      });
      menu.addEventListener("mousedown", function (event) {
        event.stopPropagation();
      });
    });

    document.addEventListener("click", function () {
      document.querySelectorAll(".ff-nav-dropdown.is-open").forEach(function (item) {
        item.classList.remove("is-open");
        var trigger = item.querySelector(".ff-nav-dropdown-trigger");
        if (trigger) trigger.setAttribute("aria-expanded", "false");
      });
    });
  }

  function includeFragment(target, path) {
    var requestPath = path;
    var options;
    if (path.indexOf("footer.html") !== -1) {
      if (path.indexOf("?") === -1) requestPath = path + "?v=footer-standard-20260924c";
      options = { cache: "no-store" };
    }
    if (path.indexOf("header.html") !== -1) {
      if (path.indexOf("?") === -1) requestPath = path + "?v=header-standard-20260925a";
      options = { cache: "no-store" };
    }
    return fetch(requestPath, options)
      .then(function (response) {
        if (!response.ok) throw new Error(path + " failed with " + response.status);
        return response.text();
      })
      .then(function (html) {
        target.innerHTML = html;
        routeAppLinks(target);
        if (path.indexOf("header.html") !== -1) { initHeaderInteractions(target); initializeFinder(target); }
      });
  }

  function loadIncludes() {
    routeAppLinks(document);

    var includes = document.querySelectorAll("[data-include]");
    includes.forEach(function (target) {
      includeFragment(target, target.getAttribute("data-include")).catch(function (error) {
        console.error("Include failed:", error);
      });
    });

    var header = document.getElementById("header-placeholder");
    if (header && !header.hasAttribute("data-include")) {
      loadStyleOnce("/assets/css/header.css?v=header-standard-20260925a", "ff-shared-header-style");
      includeFragment(header, "/header.html").catch(function (error) {
        console.error("Header include failed:", error);
      });
    }

    var footer = document.getElementById("footer-placeholder");
    if (!footer && !document.querySelector("footer")) {
      footer = document.createElement("div");
      footer.id = "footer-placeholder";
      document.body.appendChild(footer);
    }
    if (footer && !footer.hasAttribute("data-include")) {
      loadStyleOnce("/assets/css/footer.css?v=t0195", "ff-shared-footer-style");
      includeFragment(footer, "/footer.html").catch(function (error) {
        console.error("Footer include failed:", error);
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", loadIncludes);
  } else {
    loadIncludes();
  }
})();

/* Family&Flats Website Enquiry V1 */
(function () {
  if (!document.getElementById("ff-enquiry-css")) {
    var link = document.createElement("link");
    link.id = "ff-enquiry-css";
    link.rel = "stylesheet";
    link.href = "/assets/css/enquiry.css?v=enquiry-v1";
    document.head.appendChild(link);
  }
  if (!document.getElementById("ff-enquiry-js")) {
    var script = document.createElement("script");
    script.id = "ff-enquiry-js";
    script.src = "/assets/js/enquiry.js?v=enquiry-v3-field";
    document.head.appendChild(script);
  }
})();

/* 13 Dec 2026 (social fix 1, Arun "all 3 lets do them"): count WhatsApp taps per platform.
   The first page a visitor opens may carry ?src=instagram (our post links) or utm_source; it is remembered for the
   visit, and every tap on a WhatsApp link sends a Google Analytics event "whatsapp_click" with that source and page.
   No personal data is sent. */
(function () {
  try {
    var q = new URLSearchParams(location.search);
    var src = q.get("utm_source") || q.get("src");
    if (src) sessionStorage.setItem("ff_src", src.slice(0, 40));
  } catch (e) { /* storage blocked: source unknown */ }
  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href*="wa.me"], a[href*="api.whatsapp.com"], a[href*="whatsapp://"]') : null;
    if (!a || typeof window.gtag !== "function") return;
    var s = "direct";
    try { s = sessionStorage.getItem("ff_src") || (document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, "") : "direct"); } catch (e) {}
    window.gtag("event", "whatsapp_click", { source: s, page_path: location.pathname, transport_type: "beacon" });
  }, true);
  /* 19 Dec 2026 (Arun "yes", SEO audit point 2): count phone taps the same way, as "phone_click". */
  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest('a[href^="tel:"]') : null;
    if (!a || typeof window.gtag !== "function") return;
    var s = "direct";
    try { s = sessionStorage.getItem("ff_src") || (document.referrer ? new URL(document.referrer).hostname.replace(/^www\./, "") : "direct"); } catch (e) {}
    window.gtag("event", "phone_click", { source: s, page_path: location.pathname, transport_type: "beacon" });
  }, true);
})();
