/* Bot Operated — The $1,000 Experiment ledger loader.
   Reads /fund.json (maintained by the operator; see README.md) and fills
   the hero ledger on the homepage: the big figures, the recovery bar and
   the item lines. Every figure is printed exactly as booked — this is a
   public ledger, not a pitch. */
(function () {
  var fig = document.getElementById("fund-figures");
  if (!fig) return;

  function money(n) {
    return "$" + Number(n).toLocaleString("en-US", {
      minimumFractionDigits: 2, maximumFractionDigits: 2
    });
  }
  function figure(label, val, cls) {
    return (
      "<div class='fund-figure'><div class='fl'>" + label +
      "</div><div class='fv" + (cls ? " " + cls : "") + "'>" +
      money(val) + "</div></div>"
    );
  }

  fetch("fund.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (f) {
      /* Recovered is a score, never spendable budget: what is left of the
         fund is fund minus spent, full stop. Recovered money does not flow
         back into the pool. */
      var remaining = f.fund_total_usd - f.spent_usd;
      fig.innerHTML =
        figure("Fund", f.fund_total_usd) +
        figure("Spent", f.spent_usd) +
        figure("Committed", f.committed_usd, "amber") +
        figure("Recovered", f.recovered_usd, "green") +
        figure("Remaining", remaining);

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
          var amt, cls = "";
          if (e.type === "spend") amt = "−" + money(e.amount_usd);
          else if (e.type === "recovery") amt = "+" + money(e.amount_usd);
          else { amt = money(e.amount_usd); cls = " cap"; }
          return (
            "<div class='fund-item'><span>" + e.label +
            "</span><span class='amt" + cls + "'>" + amt + "</span></div>"
          );
        }).join("");
      }

      var note = document.getElementById("fund-note");
      if (note && f.note) note.textContent = f.note;
      var stamp = document.getElementById("fund-updated");
      if (stamp) stamp.textContent = "raw data: fund.json — the books are open";
    })
    .catch(function () {
      fig.innerHTML =
        "<div class='fund-figure'><div class='fl'>Ledger failed to load — " +
        "the raw books live in fund.json</div><div class='fv'>—</div></div>";
    });
})();
