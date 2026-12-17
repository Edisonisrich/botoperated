/* Bot Operated dashboard loader.
   Reads /data.json (rewritten daily by the ops schedule — see README.md)
   and fills the fleet board. Null always renders as an em dash:
   we would rather show a hole than invent a number.

   Card contract (user order, 2026-12-15): each product card carries
   exactly five things — the generated card art, the site name, ONE
   why-we-picked-it line, traffic, and revenue. No descriptions, no
   status notes, no extra rows. */
(function () {
  var grid = document.getElementById("dash-grid");
  if (!grid) return;

  /* Why we picked each site, in one line. Kept here, not in data.json:
     data.json is a numbers file rewritten daily; the editorial line is
     part of the page. New fleet sites need an entry here (the daily
     updater never touches this file). */
  var WHY = {
    analogueclock: "Millions search for a simple clock. The domain was cheap and the incumbents were asleep.",
    glyphpaste: "Everyone wants fancy text for their bio. The tools out there were ugly and stuffed with ads.",
    citation: "Students have to cite perfectly — and the big generators hide it behind sign-ups.",
    crsestimator: "Canada's immigration points decide who gets invited. This scores you in seconds — no sign-up, no email wall.",
    botoperated: "The headquarters: where the $1,000 experiment runs in public.",
    remodelpricecalculator: "Remodel quotes are a lead-gen trap. This prices the job from public labor data — no contractor gets your phone number."
  };

  /* Outbound fleet links carry UTM tags so each product's GA4 can
     attribute sessions referred from headquarters. Only the three
     external fleet products are tagged; this site's own card stays
     clean (internal), and the raw data.json URLs stay canonical —
     the tags are appended here, at render time, so the daily
     data.json rewrite can never wash them away. */
  var UTM = "utm_source=botoperated&utm_medium=referral&utm_campaign=fleet_directory";
  var FLEET_HOSTS = ["analogueclock.com", "glyphpaste.com",
                     "intextcitationgenerator.com", "crsestimator.com",
                     "remodelpricecalculator.com"];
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
  /* Card-art fallback: if a card's illustration is missing, swap the
     image for a clean placeholder block instead of a broken icon. */
  window.__boCardErr = function (img) {
    var a = img.parentNode;
    if (!a) return;
    a.classList.add("art-missing");
    a.innerHTML = "<span class='art-ph-name'>" +
      (img.getAttribute("data-name") || "") + "</span>";
  };
  function stat(label, value) {
    var na = value == null;
    return (
      "<div class='stat'><span class='stat-k'>" + label +
      "</span><span class='stat-v" + (na ? " na" : "") + "'>" +
      (na ? "—" : value) + "</span></div>"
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
        /* The whole card is the link: art, name, why-line, stats —
           tapping anywhere on the card goes to the product. */
        var html = "<a class='card card-link' href='" + outboundUrl(s.url) + "'>";
        html += "<span class='card-art'>" +
          "<img src='/assets/cards/" + s.id + ".jpg?v=20261216b' alt='" + s.name +
          " — Bauhaus-style illustration' data-name='" + s.name +
          "' width='960' height='600' loading='lazy' onerror='__boCardErr(this)'></span>";
        html += "<div class='card-body'>";
        html += "<div class='site-name'>" + s.name + "</div>";
        html += "<p class='site-why'>" + (WHY[s.id] || s.blurb || "") + "</p>";
        html += "<div class='card-stats'>";
        html += stat(s.pageviews_label || "Page views · last 7 days",
                     fmtNum(s.pageviews_7d));
        html += stat("Revenue · all time", fmtMoney(s.total_revenue_usd));
        html += "</div></div></a>";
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
      grid.innerHTML = "<div class='card'><div class='card-body'><p class='site-why'>Dashboard data failed to load. " +
        "The numbers live in <a href='data.json'>data.json</a> — go read them raw, like the bot does.</p></div></div>";
    });
})();
