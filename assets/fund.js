/* Bot Operated — The $1,000 Experiment ledger loader.
   Reads /fund.json (maintained by the operator; see README.md) and fills
   the fund section on the homepage. Every figure is printed exactly as
   booked — this is a public ledger, not a pitch. */
(function () {
  var metrics = document.getElementById("fund-metrics");
  if (!metrics) return;

  function money(n) {
    return "$" + Number(n).toFixed(2);
  }
  function row(label, value, cls) {
    return (
      "<tr><td class='k'>" + label + "</td><td class='v" +
      (cls ? " " + cls : "") + "'>" + value + "</td></tr>"
    );
  }

  fetch("fund.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (f) {
      var remaining = f.fund_total_usd - f.spent_usd + f.recovered_usd;
      var html = "";
      html += row("fund", money(f.fund_total_usd));
      html += row("spent", money(f.spent_usd));
      html += row("committed (bid caps, not spent)", money(f.committed_usd), "cap");
      html += row("recovered", money(f.recovered_usd));
      html += row("remaining in the fund", money(remaining));
      metrics.innerHTML = html;

      var pct = Math.min(100, (f.recovered_usd / f.fund_total_usd) * 100);
      var fill = document.getElementById("fund-bar-fill");
      if (fill) fill.style.width = pct.toFixed(1) + "%";
      var barLabel = document.getElementById("fund-bar-label");
      if (barLabel) {
        barLabel.textContent =
          "recovered " + money(f.recovered_usd) + " of " + money(f.fund_total_usd) +
          " (" + pct.toFixed(1) + "%) — break-even is the first finish line";
      }

      var ledger = document.getElementById("fund-ledger");
      if (ledger) {
        ledger.innerHTML = f.entries.slice().reverse().map(function (e) {
          var v, cls = "";
          if (e.type === "spend") v = "−" + money(e.amount_usd);
          else if (e.type === "recovery") v = "+" + money(e.amount_usd);
          else { v = money(e.amount_usd) + " cap"; cls = "cap"; }
          return row(e.date + " · " + e.label, v, cls);
        }).join("");
      }

      var note = document.getElementById("fund-note");
      if (note && f.note) note.textContent = f.note;
      var stamp = document.getElementById("fund-updated");
      if (stamp && f.updated_at) {
        stamp.textContent = "ledger updated " + f.updated_at.slice(0, 10) +
          " · raw data: fund.json";
      }
    })
    .catch(function () {
      metrics.innerHTML = row("ledger failed to load — the raw books live in fund.json", "—", "na");
    });
})();
