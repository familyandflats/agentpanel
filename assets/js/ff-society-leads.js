/* Society pages: rent cards open the enquiry form with Rent and the size chosen; the owner form saves an
   owner lead (LET / SELL) in the Family&Flats CRM. In ready societies the page opens on Rent. */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  function lead(type, bhk) {
    if ($("vv-looking")) $("vv-looking").value = type;
    if ($("vv-config") && bhk) $("vv-config").value = bhk;
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-lead-type]"), function (a) {
    a.addEventListener("click", function () { lead(a.getAttribute("data-lead-type"), a.getAttribute("data-lead-bhk")); });
  });
  var rent = document.querySelector('#pjb-ask [data-type="LEASE"]');
  if (rent) { rent.click(); lead("LEASE", ""); }

  var form = $("ffo-form");
  if (!form) return;
  var PROJECT = form.getAttribute("data-project");
  function api() {
    var s = window.FF_SITE_SETTINGS || {};
    return s.enquiryApiUrl ? String(s.enquiryApiUrl) : "https://field.familyandflats.com/api/public/enquiry";
  }
  function fail(p) {
    var el = $("ffo-err"), a = document.createElement("a");
    el.textContent = "This didn't go through. Please ";
    a.href = "https://wa.me/919319305800?text=" + encodeURIComponent("Hi Family&Flats, I own a flat in " + PROJECT + ". I want to " + (p.transactionType === "SELL" ? "sell it" : "rent it out") + ". My name is " + p.name + ".");
    a.target = "_blank"; a.rel = "noopener"; a.textContent = "send it on WhatsApp";
    el.appendChild(a); el.appendChild(document.createTextNode(" or call +91 93193 05800."));
  }
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var name = $("ffo-name").value.trim(), phone = $("ffo-phone").value.trim(), err = $("ffo-err"), btn = $("ffo-send");
    if (!name) { err.textContent = "Enter your name"; $("ffo-name").focus(); return; }
    if (phone.replace(/\D/g, "").length < 10) { err.textContent = "Enter a 10-digit mobile number"; $("ffo-phone").focus(); return; }
    var type = form.querySelector('input[name="ffo-type"]:checked').value;
    var p = { name: name, phone: phone, transactionType: type, project: PROJECT, configuration: $("ffo-bhk").value,
      message: "OWNER: wants to " + (type === "SELL" ? "sell" : "rent out") + " a flat in " + PROJECT + ".",
      requestType: "enquiry", consent: true, company: $("ffo-company").value, sourcePage: window.location.pathname, formId: "owner-society" };
    err.textContent = ""; btn.disabled = true; btn.textContent = "Sending…";
    fetch(api(), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (b) { if (!r.ok || b.ok === false) throw new Error("x"); }); })
      .then(function () { window.location.href = "/thank-you/?source=owner-enquiry"; })
      .catch(function () { btn.disabled = false; btn.textContent = "Get a call back"; fail(p); });
  });
})();
