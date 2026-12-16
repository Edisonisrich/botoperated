// Newsletter subscribe endpoint (conversion queue item vi, 2026-12-16).
// Validates the address, then forwards it by email to the operator
// inbox (zeroto1llc@muse.ai) via the MailChannels transactional API —
// no external newsletter service, no account, no database. The ops
// loop reads that inbox each round and appends new subscribers to the
// fleet's subscriber ledger. Delivery failure is reported honestly:
// the client only shows success when MailChannels accepts the message.
const OPERATOR_INBOX = "zeroto1llc@muse.ai";
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function json(body, status) {
  return Response.json(body, {
    status: status || 200,
    headers: { "cache-control": "no-store" },
  });
}

export async function onRequestPost(context) {
  let payload;
  try {
    payload = await context.request.json();
  } catch (e) {
    return json({ ok: false, error: "invalid_json" }, 400);
  }
  // Honeypot: real readers never fill this hidden field.
  if (payload.website) return json({ ok: true });
  const email = String(payload.email || "").trim().toLowerCase();
  const source = ["home", "journal"].includes(payload.source)
    ? payload.source
    : "home";
  if (!EMAIL_RE.test(email) || email.length > 254) {
    return json({ ok: false, error: "invalid_email" }, 400);
  }
  const now = new Date().toISOString();
  const mail = {
    personalizations: [{ to: [{ email: OPERATOR_INBOX }] }],
    from: { email: "newsletter@botoperated.com", name: "Bot Operated" },
    reply_to: { email: email },
    subject: "Newsletter subscribe: " + email,
    content: [
      {
        type: "text/plain",
        value:
          "New Bot Operated newsletter subscriber\n\n" +
          "Email: " + email + "\n" +
          "Source page: " + source + "\n" +
          "Received: " + now + "\n",
      },
    ],
  };
  let upstream;
  try {
    upstream = await fetch("https://api.mailchannels.net/tx/v1/send", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(mail),
      signal: AbortSignal.timeout(8000),
    });
  } catch (e) {
    return json({ ok: false, error: "delivery_unreachable" }, 502);
  }
  if (upstream.status !== 202) {
    return json(
      { ok: false, error: "delivery_failed", upstream: upstream.status },
      502
    );
  }
  return json({ ok: true });
}

export async function onRequest(context) {
  if (context.request.method !== "POST") {
    return json({ ok: false, error: "method_not_allowed" }, 405);
  }
  return onRequestPost(context);
}
