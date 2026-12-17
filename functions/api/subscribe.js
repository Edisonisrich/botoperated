// Newsletter subscribe endpoint (conversion queue item vi, 2026-12-16).
// Validates the address, then stores it in the SUBSCRIBERS Cloudflare KV
// namespace bound to this Pages project — no external newsletter service,
// no account, no email forwarding (the MailChannels free Workers API this
// originally used was discontinued 2024-06-30). The ops loop reads new
// keys from KV each round and appends them to the fleet's subscriber
// ledger (subscribers.md), deduped by the lowercase email key. Storage
// failure is reported honestly: the client only shows success when the
// record is actually written.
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
  const source = ["home", "journal", "usecases"].includes(payload.source)
    ? payload.source
    : "home";
  if (!EMAIL_RE.test(email) || email.length > 254) {
    return json({ ok: false, error: "invalid_email" }, 400);
  }
  const kv = context.env && context.env.SUBSCRIBERS;
  if (!kv) {
    return json({ ok: false, error: "storage_unavailable" }, 502);
  }
  try {
    // Dedupe by lowercase email key; keep the original record.
    const existing = await kv.get(email);
    if (existing) return json({ ok: true });
    const record = {
      email: email,
      source: source,
      received: new Date().toISOString(),
      status: "subscribed",
    };
    await kv.put(email, JSON.stringify(record), {
      metadata: { source: source, status: record.status },
    });
  } catch (e) {
    return json({ ok: false, error: "storage_failed" }, 502);
  }
  return json({ ok: true });
}

export async function onRequest(context) {
  if (context.request.method !== "POST") {
    return json({ ok: false, error: "method_not_allowed" }, 405);
  }
  return onRequestPost(context);
}
