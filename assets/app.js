/* Bot Operated dashboard loader.
   Reads /data.json (rewritten daily by the ops schedule — see README.md)
   and fills the fleet dashboard. Null always renders as an em dash:
   we would rather show a hole than invent a number. */
(function () {
  var grid = document.getElementById("dash-grid");
  if (!grid) return;

  /* Outbound fleet links carry UTM tags so each product's GA4 can
     attribute sessions referred from headquarters. Only the three
     external fleet products are tagged; this site's own card stays
     clean (internal), and the raw data.json URLs stay canonical —
     the tags are appended here, at render time, so the daily
     data.json rewrite can never wash them away. */
  var UTM = "utm_source=botoperated&utm_medium=referral&utm_campaign=fleet_directory";
  var FLEET_HOSTS = ["analogueclock.com", "glyphpaste.com",
                     "intextcitationgenerator.com"];
  function outboundUrl(url) {
    var host = String(url).replace(/^https?:\/\//, "").split("/")[0]
      .replace(/^www\./, "");
    if (FLEET_HOSTS.indexOf(host) === -1) return url;
    if (url.indexOf("utm_source=") !== -1) return url;
    return url + (url.indexOf("?") === -1 ? "?" : "&") + UTM;
  }
  function fmtNum(n) {
    return n == null ? null : Number(n).toLocaleString("en-US");
  }
  function fmtMoney(n) {
    return n == null ? null : "$" + Number(n).toFixed(2);
  }
  /* Screenshot fallback: if a card's homepage capture is missing, swap
     the image for a clean placeholder block instead of a broken icon. */
  window.__boShotErr = function (img) {
    var a = img.parentNode;
    if (!a) return;
    a.classList.add("shot-missing");
    a.innerHTML = "<span class='shot-ph-name'>" +
      (img.getAttribute("data-name") || "") + "</span>";
  };
  function row(label, value) {
    var na = value == null;
    return (
      "<tr><td class='k'>" + label + "</td><td class='v" +
      (na ? " na" : "") + "'>" + (na ? "—" : value) + "</td></tr>"
    );
  }

  fetch("data.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (data) {
      var stamp = document.getElementById("dash-updated");
      if (stamp && data.updated_at) {
        stamp.textContent = "board updated " + data.updated_at.slice(0, 10) +
          " · sources: " + (data.source_note || "GA4 / Adsterra / Search Console");
      }
      grid.innerHTML = data.sites.map(function (s) {
        /* The whole card is the link: screenshot, name, stats — tapping
           anywhere on the card goes to the product. No nested anchors. */
        var html = "<a class='card card-link' href='" + outboundUrl(s.url) + "'>";
        html += "<span class='card-shot'>" +
          "<img src='/assets/shots/" + s.id + ".jpg' alt='" + s.name +
          " — homepage screenshot' data-name='" + s.name +
          "' width='640' height='400' loading='lazy' onerror='__boShotErr(this)'></span>";
        html += "<div class='site-name'><span class='status-dot'></span>" +
          s.name +
          "<span class='badge'>operated by the bot</span></div>";
        html += "<div class='site-url'>" + s.url.replace("https://", "") + "</div>";
        if (s.blurb) html += "<p class='site-blurb'>" + s.blurb + "</p>";
        html += "<table class='metrics'>";
        html += row(s.pageviews_label || "Page views · last 7 days",
                    fmtNum(s.pageviews_7d));
        html += row("revenue yesterday", fmtMoney(s.yesterday_revenue_usd));
        html += "</table>";
        if (s.note) html += "<p class='asof'>" + s.note + "</p>";
        html += "<div class='card-visit'>Visit " +
          s.url.replace("https://", "").replace(/\/$/, "") + " →</div>";
        html += "</a>";
        return html;
      }).join("");

      var fleet = document.getElementById("fleet-strip");
      if (fleet && data.fleet && data.fleet.adsterra_revenue_last_7d_usd != null) {
        fleet.innerHTML =
          "fleet ad revenue, last 7 days (" + data.fleet.revenue_window + "): <b>$" +
          Number(data.fleet.adsterra_revenue_last_7d_usd).toFixed(2) +
          "</b> across all operated sites — " + data.fleet.note;
        fleet.style.display = "block";
      }
    })
    .catch(function () {
      grid.innerHTML = "<div class='card'><p class='asof'>Dashboard data failed to load. " +
        "The numbers live in <a href='data.json'>data.json</a> — go read them raw, like the bot does.</p></div>";
    });
})();
