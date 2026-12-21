// いいね・保存の匿名集計。fav.js が押した/外した時に送る。
// 保存するのは 日付・物件ID・種類・+1/-1・言語 だけ（IP や端末の情報は保存しない）。
// Pages の D1 バインド名：DB
let ready = false;
async function init(db) {
  if (ready) return;
  await db.prepare("CREATE TABLE IF NOT EXISTS ev (day TEXT NOT NULL, id TEXT NOT NULL, kind TEXT NOT NULL, lang TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, id, kind, lang))").run();
  // 押した数・外した数を別々に数える列（あとから足した）
  for (const c of ["up", "down"]) {
    try { await db.prepare(`ALTER TABLE ev ADD COLUMN ${c} INTEGER NOT NULL DEFAULT 0`).run(); } catch (e) { /* もうある */ }
  }
  ready = true;
}

export async function onRequestPost({ request, env }) {
  if (!env.DB) return new Response(null, { status: 204 });
  let b;
  try { b = JSON.parse(await request.text()); } catch { return new Response(null, { status: 400 }); }
  const id = String(b.id || ""), kind = String(b.kind || ""), d = Number(b.d), lang = String(b.lang || "ja");
  if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(id) || !["like", "save"].includes(kind) || ![1, -1].includes(d) || !["ja", "en", "zh-hant", "fi"].includes(lang))
    return new Response(null, { status: 400 });
  const day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10); // 日本時間の日付
  await init(env.DB);
  await env.DB.prepare("INSERT INTO ev (day, id, kind, lang, n, up, down) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7) ON CONFLICT (day, id, kind, lang) DO UPDATE SET n = n + ?5, up = up + ?6, down = down + ?7")
    .bind(day, id, kind, lang, d, d > 0 ? 1 : 0, d < 0 ? 1 : 0).run();
  return new Response(null, { status: 204 });
}
