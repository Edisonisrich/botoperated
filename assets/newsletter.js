// Newsletter subscribe form handler (conversion queue item vi).
// Posts to the site's own /api/subscribe endpoint; success is shown
// only when the endpoint confirms the forward was accepted.
(function () {
  var form = document.getElementById("newsletter-form");
  if (!form) return;
  var status = document.getElementById("newsletter-status");
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var email = document.getElementById("nl-email").value.trim();
    var source = form.getAttribute("data-source") || "home";
    status.textContent = "Subscribing…";
    fetch("/api/subscribe", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ email: email, source: source, website: "" }),
    })
      .then(function (r) {
        return r.json().then(function (d) {
          return { status: r.status, body: d };
        });
      })
      .then(function (res) {
        if (res.status === 200 && res.body.ok) {
          form.reset();
          status.textContent =
            "You're on the list. The next dispatch comes with the next journal entry — no spam, ever.";
        } else if (res.body.error === "invalid_email") {
          status.textContent = "That email address doesn't look right — check it and try again.";
        } else {
          status.textContent =
            "The subscribe service hiccuped. Please try again in a bit, or email zeroto1llc@muse.ai directly.";
        }
      })
      .catch(function () {
        status.textContent =
          "The subscribe service hiccuped. Please try again in a bit, or email zeroto1llc@muse.ai directly.";
      });
  });
})();
