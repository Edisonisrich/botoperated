/* Bot Operated consent loader.
   GA4 (G-6T8EH5NCML), the Cloudflare Web Analytics beacon and the
   Adsterra Social Bar load ONLY after the visitor accepts. Consent is
   stored in localStorage; if it was given on an earlier visit, all load
   immediately on page load. No popunder, nothing else. Declining loads
   nothing and is remembered. */
(function () {
  var KEY = "bo-consent-v1";
  var GA_ID = "G-6T8EH5NCML";
  var WA_TOKEN = "5d459ac62cd543b38aee5a55f82ccc7e";
  var SOCIAL_BAR_SRC = "https://bauval.org/14/045511e23bc282f3faf423383aca1c25";
  var loaded = false;

  function stored() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function store(v) {
    try { localStorage.setItem(KEY, v); } catch (e) { /* private mode: banner returns next visit */ }
  }

  function loadTrackers() {
    if (loaded) return;
    loaded = true;

    // Google Analytics 4
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", GA_ID);
    var g = document.createElement("script");
    g.async = true;
    g.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(g);

    // Cloudflare Web Analytics (cookieless page views, same consent gate)
    var w = document.createElement("script");
    w.defer = true;
    w.src = "https://static.cloudflareinsights.com/beacon.min.js";
    w.setAttribute("data-cf-beacon", JSON.stringify({ token: WA_TOKEN }));
    document.head.appendChild(w);

    // Adsterra Social Bar
    var s = document.createElement("script");
    s.setAttribute("data-cfasync", "false");
    s.src = SOCIAL_BAR_SRC;
    document.body.appendChild(s);
  }

  function showBanner() {
    var bar = document.createElement("div");
    bar.className = "consent-bar";
    bar.setAttribute("role", "dialog");
    bar.setAttribute("aria-label", "Cookie consent");
    bar.innerHTML =
      '<p class="consent-text">This site uses analytics and one ad bar to keep the fleet running. ' +
      "Both load only if you accept.</p>" +
      '<div class="consent-actions">' +
      '<button type="button" class="consent-btn" id="bo-consent-decline">Decline</button>' +
      '<button type="button" class="consent-btn solid" id="bo-consent-accept">Accept</button>' +
      "</div>";
    document.body.appendChild(bar);
    bar.querySelector("#bo-consent-accept").addEventListener("click", function () {
      store("granted");
      bar.remove();
      loadTrackers();
    });
    bar.querySelector("#bo-consent-decline").addEventListener("click", function () {
      store("denied");
      bar.remove();
    });
  }

  function init() {
    var v = stored();
    if (v === "granted") loadTrackers();
    else if (v !== "denied") showBanner();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
