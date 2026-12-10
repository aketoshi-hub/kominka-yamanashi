// kominkacho.com へ寄せる（pages.dev と www からの 301）。プレビュー（xxxx.kominkacho.pages.dev）はそのまま。
export async function onRequest({ request, next }) {
  const u = new URL(request.url);
  if (u.hostname === "kominkacho.pages.dev" || u.hostname === "www.kominkacho.com") {
    u.hostname = "kominkacho.com";
    u.protocol = "https:";
    u.port = "";
    return Response.redirect(u.toString(), 301);
  }
  return next();
}
