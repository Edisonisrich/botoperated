/* Bot Operated consent loader — fleet standard (2026-12-16).
   Decision model mirrors AnalogueClock, plus one owner extension
   (2026-12-16): in the opt-out tier, analytics load by default too.
   - A stored choice (JSON, 180-day expiry) wins. A stored denial, or a
     Global Privacy Control signal, loads nothing.
   - With no stored choice, region comes from /api/ad-region (the
     Cloudflare trusted country header, resolved by our own function):
       US/CA/JP/SG/HK/AU/NZ -> GA4 + Web Analytics + Social Bar load by
                               default; the banner is a notice with a
                               one-click decline (opt-out model).
       EU/EEA + UK (31)     -> the Social Bar loads by default;
                               analytics still wait for consent.
       everywhere else      -> nothing loads until the visitor accepts.
   - Legal pages (this site's privacy page) load nothing at all.
   - Declining after a default load stores the choice and reloads the
     page, because a loaded script cannot be unloaded. */
(function () {
  var KEY = "bo-consent-v2";
  var MAX_AGE = 180 * 24 * 60 * 60 * 1000;
  var GA_ID = "G-6T8EH5NCML";
  var WA_TOKEN = "65e9a4aa57c643c7be51c27298ab5836";
  var SOCIAL_BAR_SRC = "https://bauval.org/14/045511e23bc282f3faf423383aca1c25";
  var OPTOUT = ["US", "CA", "JP", "SG", "HK", "AU", "NZ"];
  var EU = ["AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE", "IS", "LI", "NO", "GB"];
  var LEGAL = ["/privacy.html", "/privacy"];
  var loadedGA = false, loadedWA = false, loadedAd = false, anythingLoaded = false;

  function stored() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return null;
      var o = JSON.parse(raw);
      if (!o || (o.choice !== "granted" && o.choice !== "denied")) return null;
      if (!o.expiresAt || o.expiresAt <= Date.now()) return null;
      return o.choice;
    } catch (e) { return null; }
  }
  function store(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ choice: choice, expiresAt: Date.now() + MAX_AGE })); } catch (e) { /* private mode: banner returns next visit */ }
  }
  function gpc() {
    try { return navigator.globalPrivacyControl === true; } catch (e) { return false; }
  }
  function isLegal() { return LEGAL.indexOf(location.pathname) !== -1; }

  function loadGA() {
    if (loadedGA) return; loadedGA = true; anythingLoaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GA_ID, { anonymize_ip: true });
    var g = document.createElement("script");
    g.async = true;
    g.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(g);
  }
  function loadWA() {
    if (loadedWA) return; loadedWA = true; anythingLoaded = true;
    var w = document.createElement("script");
    w.defer = true;
    w.src = "https://static.cloudflareinsights.com/beacon.min.js";
    w.setAttribute("data-cf-beacon", JSON.stringify({ token: WA_TOKEN }));
    document.head.appendChild(w);
  }
  function loadAd() {
    if (loadedAd) return; loadedAd = true; anythingLoaded = true;
    var s = document.createElement("script");
    s.setAttribute("data-cfasync", "false");
    s.src = SOCIAL_BAR_SRC;
    document.body.appendChild(s);
  }
  function loadAll() { loadGA(); loadWA(); loadAd(); }

  var bannerText = null;
  function showBanner() {
    var bar = document.createElement("div");
    bar.className = "consent-bar";
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-label", "Cookie consent");
    bar.innerHTML =
      '<p class="consent-text"></p>' +
      '<div class="consent-actions">' +
      '<button type="button" class="consent-btn" id="bo-consent-decline">Decline</button>' +
      '<button type="button" class="consent-btn solid" id="bo-consent-accept">Accept</button>' +
      "</div>";
    bannerText = bar.querySelector(".consent-text");
    setBannerText("ask");
    document.body.appendChild(bar);
    bar.querySelector("#bo-consent-accept").addEventListener("click", function () {
      store("granted");
      bar.remove();
      loadAll();
    });
    bar.querySelector("#bo-consent-decline").addEventListener("click", function () {
      var had = anythingLoaded;
      store("denied");
      bar.remove();
      if (had) location.reload();
    });
  }
  function setBannerText(mode) {
    if (!bannerText) return;
    var link = ' <a href="/privacy.html">Privacy</a>';
    if (mode === "notice-all") {
      bannerText.innerHTML = "Analytics and one ad bar are on by default in your region — they keep the fleet running. Decline turns them off." + link;
    } else if (mode === "notice-ad") {
      bannerText.innerHTML = "One ad bar is on by default in your region. Analytics stay off unless you accept." + link;
    } else {
      bannerText.innerHTML = "This site uses analytics and one ad bar to keep the fleet running. Both load only if you accept." + link;
    }
  }

  function bindSettingsLinks() {
    document.addEventListener("click", function (e) {
      var t = e.target && e.target.closest ? e.target.closest("[data-consent-settings]") : null;
      if (!t) return;
      e.preventDefault();
      try { localStorage.removeItem(KEY); } catch (err) { /* ignore */ }
      location.reload();
    });
  }

  function init() {
    bindSettingsLinks();
    if (isLegal()) return;
    var v = stored();
    if (v === "granted") { loadAll(); return; }
    if (v === "denied" || gpc()) return;
    showBanner();
    if (typeof window.fetch !== "function") return;
    window.fetch("/api/ad-region", { credentials: "same-origin", cache: "no-store" })
      .then(function (r) { return r && r.ok ? r.json() : null; })
      .then(function (p) {
        var region = p && typeof p.region === "string" ? p.region.toUpperCase() : "";
        if (!/^[A-Z]{2}$/.test(region) || region === "XX" || region === "T1") return;
        if (stored()) return; /* the visitor chose while we looked */
        if (OPTOUT.indexOf(region) !== -1) { loadAll(); setBannerText("notice-all"); }
        else if (EU.indexOf(region) !== -1) { loadAd(); setBannerText("notice-ad"); }
      })
      .catch(function () { /* region unknown: consent-only */ });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
