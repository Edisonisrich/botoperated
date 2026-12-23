/* Bot Operated — hero revenue block.
   The big number is the ledger's Recovered figure from /fund.json
   (maintained by the operator; see README.md) — a score, never spendable
   budget. The chart plots two lines from /data.json: the fleet's daily
   ad revenue (fleet.daily_revenue, complete days only) and its running
   cumulative total (fleet.revenue_base_usd + the daily series). Plain
   SVG, no libraries; hovering (or tapping) a day shows that day's
   daily and cumulative figures in a tooltip. */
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

  /* Count-up polish (2026-12-23): the Recovered score rolls up from $0
     over ~0.9s when the ledger value lands; reduced-motion users and
     no-rAF browsers get the final figure instantly. */
  var reduceMotion = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function setRecovered(n) {
    if (reduceMotion || !window.requestAnimationFrame) {
      totalEl.textContent = money(n); return;
    }
    var start = null, dur = 900;
    function step(ts) {
      if (!start) start = ts;
      var t = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - t, 3);
      totalEl.textContent = money(n * eased);
      if (t < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  fetch("fund.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (f) { setRecovered(f.recovered_usd); })
    .catch(function () { /* keep the static value baked into the HTML */ });

  function draw(series, base) {
    /* Responsive geometry: the SVG scales to the card via viewBox, and on
       narrow screens we switch to a shorter, wider-lettered coordinate
       system so labels stay legible instead of shrinking with the card. */
    var mobile = (chartEl.clientWidth || 720) < 600;
    var W = mobile ? 420 : 720, H = mobile ? 235 : 210;
    var pL = 10, pR = mobile ? 46 : 48, pT = mobile ? 30 : 26, pB = 28;
    var fLab = mobile ? 16 : 13, fAxis = mobile ? 15 : 12, fBase = mobile ? 15 : 11;
    var iw = W - pL - pR, ih = H - pT - pB, n = series.length;
    var cum = [], run = base, dMax = 0, peak = 0;
    series.forEach(function (e, i) {
      run += e.revenue_usd;
      cum.push(run);
      if (e.revenue_usd > dMax) { dMax = e.revenue_usd; peak = i; }
    });
    var cMin = base, cMax = cum[n - 1];
    if (!(dMax > 0) || !(cMax > cMin)) return;
    function x(i) { return pL + (n === 1 ? iw / 2 : (i * iw) / (n - 1)); }
    function yD(v) { return pT + (1 - v / dMax) * ih; }
    function yC(v) { return pT + (1 - (v - cMin) / (cMax - cMin)) * ih; }
    function pts(fn, vals) {
      return vals.map(function (v, i) {
        return x(i).toFixed(1) + "," + fn(v).toFixed(1);
      }).join(" ");
    }
    var dailyVals = series.map(function (e) { return e.revenue_usd; });
    var areaTop = pts(yD, dailyVals);
    var baseY = yD(0);
    /* Peak label: keep it inside the plot — anchor it away from whichever
       edge the peak sits near. End label: anchored to the LEFT of the final
       point so the cumulative figure can never run off the card edge. */
    var pkX = x(peak), pkAnchor = "middle", pkTx = pkX;
    var endLeft = x(n - 1) - 10 - (("$" + cMax.toFixed(2)).length * fLab * 0.62);
    var pkHalf = (("$" + dMax.toFixed(2) + "/day").length * fLab * 0.62) / 2;
    if (pkX < 64) pkAnchor = "start";
    else if (pkX > W - 64 || pkX + pkHalf > endLeft - 6) { pkAnchor = "end"; pkTx = pkX - 12; }
    /* On mobile the labels are relatively bigger: park the end label above
       the final point instead of beside it, clear of the peak label. */
    var endTx = x(n - 1) - 10, endTy = yC(cMax) + 4;
    if (mobile && peak !== n - 1) { endTx = x(n - 1) - 2; endTy = yC(cMax) - 10; }
    var svg =
      "<svg viewBox='0 0 " + W + " " + H + "' xmlns='http://www.w3.org/2000/svg' aria-hidden='true'>" +
      "<line x1='" + pL + "' y1='" + baseY + "' x2='" + (W - pR) + "' y2='" + baseY + "' stroke='#141414' stroke-width='2'/>" +
      "<path d='M" + areaTop.replace(/ /g, " L") + " L" + x(n - 1).toFixed(1) + "," + baseY + " L" + x(0).toFixed(1) + "," + baseY + " Z' fill='#F2B705' fill-opacity='0.35'/>" +
      "<polyline points='" + areaTop + "' fill='none' stroke='#D93636' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'/>" +
      "<polyline points='" + pts(yC, cum) + "' fill='none' stroke='#141414' stroke-width='3' stroke-linejoin='round' stroke-linecap='round'/>" +
      "<circle cx='" + pkX + "' cy='" + yD(dMax) + "' r='5' fill='#D93636'/>" +
      "<text x='" + pkTx + "' y='" + (yD(dMax) - 12) + "' text-anchor='" + pkAnchor + "' font-size='" + fLab + "' font-weight='800' fill='#D93636'>$" + dMax.toFixed(2) + "/day</text>" +
      "<circle cx='" + x(n - 1) + "' cy='" + yC(cMax) + "' r='5' fill='#141414'/>" +
      "<text x='" + endTx + "' y='" + endTy + "' text-anchor='end' font-size='" + fLab + "' font-weight='800' fill='#141414'>$" + cMax.toFixed(2) + "</text>" +
      "<text x='" + (W - pR + 10) + "' y='" + (baseY + 4) + "' font-size='" + fBase + "' fill='#6B6455'>$" + cMin.toFixed(0) + "</text>" +
      "<text x='" + pL + "' y='" + (H - 6) + "' font-size='" + fAxis + "' fill='#6B6455'>" + series[0].date.slice(5) + "</text>" +
      "<text x='" + (W - pR) + "' y='" + (H - 6) + "' text-anchor='end' font-size='" + fAxis + "' fill='#6B6455'>" + series[n - 1].date.slice(5) + "</text>" +
      "<g class='hov' style='display:none'>" +
      "<line class='hov-line' y1='" + pT + "' y2='" + baseY + "' stroke='#141414' stroke-width='1.5' stroke-dasharray='4 4'/>" +
      "<circle class='hov-d' r='5.5' fill='#fff' stroke='#D93636' stroke-width='3'/>" +
      "<circle class='hov-c' r='5.5' fill='#fff' stroke='#141414' stroke-width='3'/>" +
      "</g>" +
      "<g class='hits'></g>" +
      "</svg>";
    chartEl.innerHTML = svg +
      "<div class='rev-tip' id='rev-tip'></div>";

    var svgEl = chartEl.querySelector("svg");
    var hits = chartEl.querySelector(".hits");
    var hov = chartEl.querySelector(".hov");
    var hLine = chartEl.querySelector(".hov-line");
    var hD = chartEl.querySelector(".hov-d");
    var hC = chartEl.querySelector(".hov-c");
    var tip = document.getElementById("rev-tip");
    var NS = "http://www.w3.org/2000/svg";

    function show(i) {
      hov.style.display = "";
      hLine.setAttribute("x1", x(i)); hLine.setAttribute("x2", x(i));
      hD.setAttribute("cx", x(i)); hD.setAttribute("cy", yD(dailyVals[i]));
      hC.setAttribute("cx", x(i)); hC.setAttribute("cy", yC(cum[i]));
      tip.innerHTML =
        "<span class='tt-date'>" + series[i].date + "</span><br>" +
        "Daily: " + money(dailyVals[i]) + " · Total: " + money(cum[i]);
      var frac = x(i) / W;
      tip.style.left = (frac * 100) + "%";
      tip.style.top = "0px";
      tip.style.transform =
        frac < 0.2 ? "translate(0,-8px)" :
        frac > 0.8 ? "translate(-100%,-8px)" : "translate(-50%,-8px)";
      tip.classList.add("on");
    }
    function hide() {
      hov.style.display = "none";
      tip.classList.remove("on");
    }
    for (var i = 0; i < n; i++) {
      (function (i) {
        var r = document.createElementNS(NS, "rect");
        var x0 = i === 0 ? 0 : (x(i - 1) + x(i)) / 2;
        var x1 = i === n - 1 ? W : (x(i) + x(i + 1)) / 2;
        r.setAttribute("x", x0);
        r.setAttribute("y", 0);
        r.setAttribute("width", x1 - x0);
        r.setAttribute("height", H);
        r.setAttribute("fill", "#fff");
        r.setAttribute("fill-opacity", "0");
        r.addEventListener("pointerenter", function () { show(i); });
        r.addEventListener("pointermove", function () { show(i); });
        hits.appendChild(r);
      })(i);
    }
    svgEl.addEventListener("pointerleave", hide);

    if (noteEl) {
      noteEl.innerHTML =
        "Daily revenue across the fleet, " + series[0].date + " to " +
        series[n - 1].date + " — peak day " + money(dMax) + " on " +
        series[peak].date + ", cumulative " + money(cMax) +
        ". The full books: <a href='/fund.json'>fund.json</a>";
    }
  }

  /* Cache the series so a resize across the mobile breakpoint can redraw
     with the other geometry (rotating a phone, docking a window). */
  var cached = null, drawnMobile = null, rzTimer = null;
  function render() {
    if (!cached) return;
    var m = (chartEl.clientWidth || 720) < 600;
    if (drawnMobile === m) return;
    drawnMobile = m;
    draw(cached.s, cached.b);
  }
  window.addEventListener("resize", function () {
    clearTimeout(rzTimer);
    rzTimer = setTimeout(render, 200);
  });

  fetch("data.json", { cache: "no-cache" })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      var s = (d.fleet && d.fleet.daily_revenue) || [];
      var b = (d.fleet && d.fleet.revenue_base_usd) || 0;
      if (s.length >= 2) { cached = { s: s, b: b }; render(); }
    })
    .catch(function () { /* chart stays empty; the number above still reads */ });
})();
