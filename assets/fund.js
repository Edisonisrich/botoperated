/* Bot Operated — The $1,000 Experiment ledger loader.
   Reads /fund.json (maintained by the operator; see README.md) and fills
   the hero ledger figures on the homepage. Every figure is printed
   exactly as booked — this is a public ledger, not a pitch. */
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
    })
    .catch(function () {
      fig.innerHTML =
        "<div class='fund-figure'><div class='fl'>Ledger failed to load — " +
        "the raw books live in fund.json</div><div class='fv'>—</div></div>";
    });
})();
