/* Outbound fleet click counting (conversion queue item vii, 2026-12-16).
   One delegated listener: a click on any link to a fleet site beacons the
   site id to /api/click, which increments the CLICKS KV counters. The
   navigation itself is never intercepted, delayed or rewritten — the
   hrefs keep their UTM tags and the beacon rides along via sendBeacon
   (fetch keepalive as fallback). If counting fails, the reader notices
   nothing. */
(function () {
  var HOST_TO_ID = {
    "analogueclock.com": "analogueclock",
    "glyphpaste.com": "glyphpaste",
    "intextcitationgenerator.com": "citation",
    "crsestimator.com": "crsestimator",
    "remodelpricecalculator.com": "remodel"
  };
  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest("a[href]") : null;
    if (!a) return;
    var id;
    try {
      var host = new URL(a.href).hostname.replace(/^www\./, "");
      id = HOST_TO_ID[host];
    } catch (e) {
      return;
    }
    if (!id) return;
    var body = JSON.stringify({ to: id });
    try {
      if (navigator.sendBeacon) {
        navigator.sendBeacon(
          "/api/click",
          new Blob([body], { type: "application/json" })
        );
      } else {
        fetch("/api/click", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: body,
          keepalive: true
        }).catch(function () {});
      }
    } catch (e) {
      /* counting must never break navigation */
    }
  });
})();
