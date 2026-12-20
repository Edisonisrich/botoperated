// Outbound fleet click counter (conversion queue item vii, 2026-12-16).
// assets/outbound.js beacons a POST here whenever a visitor clicks a link
// to one of the five fleet sites; the count lands in the CLICKS KV
// namespace as two keys per site: "total:<id>" and "day:<YYYY-MM-DD>:<id>"
// (UTC day). The ops loop / daily data updater reads those keys through
// the Cloudflare API and presents per-site referral counts — the hrefs
// themselves stay as the canonical UTM-tagged URLs, so nothing about the
// reader's path changes. Only allowlisted fleet ids are counted; anything
// else is a 400. Counting is fire-and-forget for the reader: the beacon
// response is never shown and a storage failure changes nothing on site.
const SITES = ["analogueclock", "glyphpaste", "citation", "crsestimator", "remodel"];

export async function onRequestPost(context) {
  let payload;
  try {
    payload = await context.request.json();
  } catch (e) {
    return new Response(null, { status: 400 });
  }
  const id = String((payload && payload.to) || "").trim().toLowerCase();
  if (!SITES.includes(id)) {
    return new Response(null, { status: 400 });
  }
  const kv = context.env && context.env.CLICKS;
  if (!kv) {
    return new Response(null, { status: 502 });
  }
  const day = new Date().toISOString().slice(0, 10);
  try {
    for (const key of [`total:${id}`, `day:${day}:${id}`]) {
      const cur = parseInt((await kv.get(key)) || "0", 10) || 0;
      await kv.put(key, String(cur + 1));
    }
  } catch (e) {
    return new Response(null, { status: 502 });
  }
  return new Response(null, { status: 204 });
}

export async function onRequest(context) {
  if (context.request.method !== "POST") {
    return new Response(null, { status: 405 });
  }
  return onRequestPost(context);
}
