// 海外版の相談フォーム（/en/contact/ など）の送信先。
// Cloudflare Email Service の REST API で、窓口のアドレス（CONTACT_TO）へ届ける。
// Pages の環境変数：CF_ACCOUNT_ID, EMAIL_API_TOKEN（秘密）, CONTACT_TO, EMAIL_FROM（任意、既定 support@kominkacho.com）, TURNSTILE_SECRET（秘密、任意）
const LANGS = ["en", "zh-hant", "fi"];
const TYPES = { general: "General question", visit: "On-site inspection on your behalf", online: "Online consultation" };

function back(origin, lang, ok, reason) {
  const l = LANGS.includes(lang) ? lang : "en";
  const u = new URL(ok ? `/${l}/contact/thanks/` : `/${l}/contact/`, origin);
  if (!ok) u.searchParams.set("error", reason || "send");
  return Response.redirect(u.toString(), 303);
}

export async function onRequestPost({ request, env }) {
  const origin = new URL(request.url).origin;
  let f;
  try { f = await request.formData(); } catch { return back(origin, "en", false, "form"); }
  const g = (k, n = 2000) => String(f.get(k) || "").trim().slice(0, n);
  const lang = g("lang", 10);
  if (g("website")) return back(origin, lang, true); // 迷惑投稿よけ（人には見えない欄）
  const name = g("name", 200), email = g("email", 200), country = g("country", 100);
  const type = TYPES[g("type", 20)] ? g("type", 20) : "general";
  const prop = g("property", 120), msg = g("message", 8000);
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !msg || g("consent", 5) !== "yes") return back(origin, lang, false, "fields");
  if (env.TURNSTILE_SECRET) {
    const body = new FormData();
    body.append("secret", env.TURNSTILE_SECRET);
    body.append("response", g("cf-turnstile-response", 4000));
    body.append("remoteip", request.headers.get("CF-Connecting-IP") || "");
    const v = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body }).then(r => r.json()).catch(() => ({}));
    if (!v.success) return back(origin, lang, false, "captcha");
  }
  if (!env.CF_ACCOUNT_ID || !env.EMAIL_API_TOKEN || !env.CONTACT_TO) return back(origin, lang, false, "setup");
  const text = [
    `Kominkacho contact form (${lang})`, "",
    `Name: ${name}`, `Email: ${email}`, `Country: ${country}`, `Type: ${TYPES[type]}`,
    `Property: ${prop || "-"}${prop ? `  ${origin}/${lang}/p/${prop}/` : ""}`, "", msg, "",
    `Sent: ${new Date().toISOString()}  IP country: ${request.headers.get("CF-IPCountry") || "-"}`,
  ].join("\n");
  const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${env.CF_ACCOUNT_ID}/email/sending/send`, {
    method: "POST",
    headers: { Authorization: `Bearer ${env.EMAIL_API_TOKEN}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      to: env.CONTACT_TO, from: env.EMAIL_FROM || "support@kominkacho.com",
      subject: `[Kominkacho] ${TYPES[type]}${prop ? " / " + prop : ""} — ${name} (${country || "?"})`,
      text, reply_to: email,
    }),
  }).catch(e => { console.log("email send error", String(e)); return null; });
  if (r && !r.ok) console.log("email send failed", r.status, await r.text().catch(() => ""));
  return back(origin, lang, !!(r && r.ok), "send");
}

export async function onRequestGet({ request }) {
  return Response.redirect(new URL("/en/contact/", request.url).toString(), 302);
}
