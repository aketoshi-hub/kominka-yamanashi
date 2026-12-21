// 運営だけが見る集計（/admin/ から読む）。Cloudflare Access で守り、ここでも Access の署名を確かめる。
// Pages の環境変数：ACCESS_TEAM_DOMAIN（例 xxxx.cloudflareaccess.com）, ACCESS_AUD（Access アプリの AUD タグ）
// どちらか未設定なら、誰にも見せない。
const b64u = s => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((s.length + 3) % 4)), c => c.charCodeAt(0));
let jwks = null, jwksAt = 0;

async function verify(token, env) {
  const [h, p, s] = (token || "").split(".");
  if (!s) return null;
  const head = JSON.parse(new TextDecoder().decode(b64u(h)));
  const body = JSON.parse(new TextDecoder().decode(b64u(p)));
  if (Date.now() - jwksAt > 3600e3 || !jwks) {
    jwks = (await fetch(`https://${env.ACCESS_TEAM_DOMAIN}/cdn-cgi/access/certs`).then(r => r.json())).keys;
    jwksAt = Date.now();
  }
  const jwk = jwks.find(k => k.kid === head.kid);
  if (!jwk) return null;
  const key = await crypto.subtle.importKey("jwk", jwk, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const ok = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, b64u(s), new TextEncoder().encode(`${h}.${p}`));
  const aud = [].concat(body.aud || []);
  if (!ok || !aud.includes(env.ACCESS_AUD) || body.exp * 1000 < Date.now() || body.iss !== `https://${env.ACCESS_TEAM_DOMAIN}`) return null;
  return body.email || "ok";
}

const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" } });

export async function onRequestGet({ request, env }) {
  if (!env.ACCESS_TEAM_DOMAIN || !env.ACCESS_AUD) return json({ error: "not_configured" }, 503);
  let who = null;
  try { who = await verify(request.headers.get("Cf-Access-Jwt-Assertion"), env); } catch { who = null; }
  if (!who) return json({ error: "forbidden" }, 403);
  if (!env.DB) return json({ error: "no_db" }, 503);
  const day = new Date(Date.now() + 9 * 3600e3);
  const since = new Date(day - 6 * 86400e3).toISOString().slice(0, 10);
  try {
    const all = await env.DB.prepare("SELECT id, kind, SUM(n) AS n, SUM(CASE WHEN day >= ?1 THEN n ELSE 0 END) AS w FROM ev GROUP BY id, kind").bind(since).all();
    const daily = await env.DB.prepare("SELECT day, kind, SUM(CASE WHEN n > 0 THEN n ELSE 0 END) AS up, SUM(CASE WHEN n < 0 THEN -n ELSE 0 END) AS down FROM ev WHERE day >= ?1 GROUP BY day, kind ORDER BY day").bind(new Date(day - 29 * 86400e3).toISOString().slice(0, 10)).all();
    const langs = await env.DB.prepare("SELECT lang, kind, SUM(n) AS n FROM ev GROUP BY lang, kind").all();
    return json({ who, since, rows: all.results, daily: daily.results, langs: langs.results });
  } catch (e) {
    if (String(e).includes("no such table")) return json({ who, since, rows: [], daily: [], langs: [] });
    throw e;
  }
}
