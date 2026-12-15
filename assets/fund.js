/* Bot Operated — hero revenue block.
   The big number is the ledger's Recovered figure from /fund.json
   (maintained by the operator; see README.md) — a score, never spendable
   budget. The chart is the fleet's daily ad revenue from /data.json
   (fleet.daily_revenue, complete days only), drawn as a plain SVG —
   no libraries, no trackers of our own in the chart itself. */
(function () {
  var totalEl = document.getElementById("rev-total");
  var chartEl = document.getElementById("rev-chart");
  var noteEl = document.getElementById("rev-note");
  if (!totalEl || !chartEl) return;

  function money(n) {
    return "$" + Number(n).toLocaleString("en-US", {
      minimumFractionDigits: 2, maximumFractionDigits: 2
    });
  }

  fetch("fund.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (f) { totalEl.textContent = money(f.recovered_usd); })
    .catch(function () { totalEl.textContent = "—"; });

  function draw(series) {
    var W = 720, H = 190, pL = 8, pR = 8, pT = 20, pB = 26;
    var max = 0, peak = 0;
    series.forEach(function (e, i) {
      if (e.revenue_usd > max) { max = e.revenue_usd; peak = i; }
    });
    if (!(max > 0)) return;
    var iw = W - pL - pR, ih = H - pT - pB, n = series.length;
    function x(i) { return pL + (n === 1 ? iw / 2 : (i * iw) / (n - 1)); }
    function y(v) { return pT + (1 - v / max) * ih; }
    var pts = series.map(function (e, i) {
      return x(i).toFixed(1) + "," + y(e.revenue_usd).toFixed(1);
    });
    var area = "M" + pts.join(" L") +
      " L" + x(n - 1).toFixed(1) + "," + (H - pB) +
      " L" + x(0).toFixed(1) + "," + (H - pB) + " Z";
    var base = y(0);
    var svg =
      "<svg viewBox='0 0 " + W + " " + H + "' xmlns='http://www.w3.org/2000/svg' aria-hidden='true'>" +
      "<line x1='" + pL + "' y1='" + base + "' x2='" + (W - pR) + "' y2='" + base + "' stroke='#141414' stroke-width='2'/>" +
      "<path d='" + area + "' fill='#F2B705' fill-opacity='0.38'/>" +
      "<polyline points='" + pts.join(" ") + "' fill='none' stroke='#D93636' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'/>" +
      "<circle cx='" + x(peak) + "' cy='" + y(max) + "' r='5' fill='#141414'/>" +
      "<text x='" + x(peak) + "' y='" + (y(max) - 10) + "' text-anchor='middle' font-size='13' font-weight='800' fill='#141414'>$" + max.toFixed(2) + "</text>" +
      "<text x='" + pL + "' y='" + (H - 6) + "' font-size='12' fill='#6B6455'>" + series[0].date.slice(5) + "</text>" +
      "<text x='" + (W - pR) + "' y='" + (H - 6) + "' text-anchor='end' font-size='12' fill='#6B6455'>" + series[n - 1].date.slice(5) + "</text>" +
      "</svg>";
    chartEl.innerHTML = svg;
    if (noteEl) {
      noteEl.innerHTML =
        "Daily revenue across the fleet, " + series[0].date + " to " +
        series[n - 1].date + " — peak " + money(max) + " on " +
        series[peak].date + ". The full books: <a href='/fund.json'>fund.json</a>";
    }
  }

  fetch("data.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      var s = (d.fleet && d.fleet.daily_revenue) || [];
      if (s.length >= 2) draw(s);
    })
    .catch(function () { /* chart stays empty; the number above still reads */ });
})();
