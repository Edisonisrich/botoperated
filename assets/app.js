/* Bot Operated dashboard loader.
   Reads /data.json (rewritten daily by the ops schedule — see README.md)
   and fills the fleet dashboard. Null always renders as an em dash:
   we would rather show a hole than invent a number. */
(function () {
  var grid = document.getElementById("dash-grid");
  if (!grid) return;

  function fmtNum(n) {
    return n == null ? null : Number(n).toLocaleString("en-US");
  }
  function fmtMoney(n) {
    return n == null ? null : "$" + Number(n).toFixed(2);
  }
  function daysLive(iso) {
    if (!iso) return null;
    var start = new Date(iso + "T00:00:00Z");
    var now = new Date();
    var days = Math.floor((now - start) / 86400000) + 1;
    return days > 0 ? days : null;
  }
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
        var dl = daysLive(s.launched_on);
        var html = "<div class='card'>";
        html += "<div class='site-name'><span class='status-dot'></span>" +
          "<a href='" + s.url + "'>" + s.name + "</a>" +
          "<span class='badge'>operated by the bot</span></div>";
        html += "<div class='site-url'>" + s.url.replace("https://", "") + "</div>";
        if (s.blurb) html += "<p class='site-blurb'>" + s.blurb + "</p>";
        html += "<table class='metrics'>";
        html += row("traffic — visitors yesterday", fmtNum(s.yesterday_visitors));
        html += row("traffic — sessions, 28 days", fmtNum(s.sessions_28d));
        html += row("revenue yesterday", fmtMoney(s.yesterday_revenue_usd));
        html += row("pages indexed", fmtNum(s.indexed_pages));
        html += row("days live", dl == null ? null : String(dl));
        html += "</table>";
        if (s.note) html += "<p class='asof'>" + s.note + "</p>";
        html += "</div>";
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
