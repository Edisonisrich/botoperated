/* Bot Operated — animation / micro-interaction polish layer (2026-12-23).
   Vanilla JS, no dependencies. Two jobs:
   1. Reveal-on-scroll: elements fade/slide in once via IntersectionObserver.
      The hidden starting state is only applied after this script adds the
      .polish-on class to <html>, so no-JS / failed-JS visitors always see
      the full page.
   2. Count-up for the dashboard card stats (.stat-v) rendered by app.js:
      numbers roll from 0 to their real value when the card first appears.
      The hero Recovered figure has its own count-up inside fund.js.
   Users who prefer reduced motion get neither effect: everything is
   shown immediately at its final value. */
(function () {
  var reduce = window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !("IntersectionObserver" in window)) return;

  document.documentElement.classList.add("polish-on");

  function fmt(el, value) {
    var raw = el.getAttribute("data-countup-raw") || "";
    var dec = raw.indexOf(".") !== -1 ? 2 : 0;
    var s = dec ? value.toFixed(2)
      : Math.round(value).toLocaleString("en-US");
    if (!dec && raw.indexOf(",") !== -1) s = Math.round(value).toLocaleString("en-US");
    return (raw.charAt(0) === "$" ? "$" : "") + s;
  }

  function countUp(el) {
    if (el.getAttribute("data-countup-done")) return;
    var raw = (el.textContent || "").trim();
    if (!raw || raw === "—" || el.classList.contains("na")) return;
    var num = parseFloat(raw.replace(/[^0-9.]/g, ""));
    if (!isFinite(num) || num <= 0) return;
    el.setAttribute("data-countup-done", "1");
    el.setAttribute("data-countup-raw", raw);
    var start = null, dur = 800;
    function step(ts) {
      if (!start) start = ts;
      var t = Math.min((ts - start) / dur, 1);
      var eased = 1 - Math.pow(1 - t, 3);
      el.textContent = fmt(el, num * eased);
      if (t < 1) requestAnimationFrame(step);
      else el.textContent = raw;
    }
    requestAnimationFrame(step);
  }

  var SEL = ".rev-block,.hero-actions,.post-card,.tool-card,.phone-col," +
    ".topic,.case-row,.callout,.rules,.nl-band,.prompt-box,.dash-grid > *";
  var seen = new WeakSet();

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      if (e.target.classList.contains("stat-v")) countUp(e.target);
      e.target.querySelectorAll(".stat-v").forEach(countUp);
      io.unobserve(e.target);
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -32px 0px" });

  function watch(root) {
    (root || document).querySelectorAll(SEL).forEach(function (el) {
      if (seen.has(el)) return;
      seen.add(el);
      el.classList.add("reveal");
      io.observe(el);
    });
  }
  watch(document);

  /* Dashboard cards are rendered by app.js after a fetch — pick them up
     (and count their stats up) when they land in the grid. */
  var grid = document.getElementById("dash-grid");
  if (grid && "MutationObserver" in window) {
    new MutationObserver(function () { watch(grid); })
      .observe(grid, { childList: true });
  }
})();
