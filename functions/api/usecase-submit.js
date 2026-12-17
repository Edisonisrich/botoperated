// Use-case submission endpoint for /use-cases/submit/ (2026-12-17).
// Validates the case, then stores it in the SUBSCRIBERS Cloudflare KV
// namespace bound to this Pages project, under keys prefixed
// "usecase:" so the review queue never mixes with subscriber records
// (subscribers are stored under their bare email key). Records land
// with status "pending_review"; the operator reads new keys from KV,
// reviews them against the published rules, and only then writes a
// case page. Storage failure is reported honestly — the client shows
// success only when the record is actually written.
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function json(body, status) {
  return Response.json(body, {
    status: status || 200,
    headers: { "cache-control": "no-store" },
  });
}

function field(payload, name, max, required) {
  const v = String(payload[name] || "").trim();
  if (required && !v) return null;
  if (v.length > max) return null;
  return v;
}

function isUrl(v) {
  return /^https?:\/\/\S+$/i.test(v);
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

  const name = field(payload, "submitter_name", 120, true);
  const achievement = field(payload, "achievement", 1000, true);
  const tools = field(payload, "tools", 300, true);
  const workflow = field(payload, "workflow", 5000, true);
  const proof = field(payload, "proof_url", 500, true);
  if (name === null || achievement === null || tools === null ||
      workflow === null || proof === null) {
    return json({ ok: false, error: "missing_fields" }, 400);
  }
  const link = field(payload, "submitter_link", 500, false);
  if (link === null || (link && !isUrl(link)) || !isUrl(proof)) {
    return json({ ok: false, error: "invalid_url" }, 400);
  }
  const email = field(payload, "contact_email", 254, false);
  if (email === null || (email && !EMAIL_RE.test(email))) {
    return json({ ok: false, error: "invalid_email" }, 400);
  }

  const kv = context.env && context.env.SUBSCRIBERS;
  if (!kv) {
    return json({ ok: false, error: "storage_unavailable" }, 502);
  }
  const received = new Date().toISOString();
  const rand = Math.random().toString(16).slice(2, 10);
  const key = "usecase:" + received + ":" + rand;
  const record = {
    submitter_name: name,
    submitter_link: link || "",
    contact_email: email ? email.toLowerCase() : "",
    achievement: achievement,
    tools: tools,
    workflow: workflow,
    proof_url: proof,
    received: received,
    status: "pending_review",
  };
  try {
    await kv.put(key, JSON.stringify(record), {
      metadata: { status: record.status },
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
