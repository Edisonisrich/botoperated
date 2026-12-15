// Returns the visitor's country as resolved by Cloudflare's trusted
// edge header (request.cf.country). This is the ONLY geo source the
// fleet consent model accepts — never language, timezone or IP lookup.
export async function onRequest(context) {
  const cf = context.request.cf;
  const country = cf && typeof cf.country === "string" ? cf.country : null;
  return Response.json(
    { region: country },
    { headers: { "cache-control": "no-store" } }
  );
}
