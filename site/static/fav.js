/* 古民家帖：いいね・保存・シェア。
   いいねと保存の中身はこの端末のブラウザ（localStorage）にだけ記録する。ログインなし。
   押した/外した時は、運営の集計用に「物件ID・種類・+1/-1・言語」だけを /api/react へ匿名で送る。 */
(function () {
  var M = location.pathname.match(/^\/(en|zh-hant|fi)\//);
  var LANG = M ? M[1] : "ja";
  var BASE = M ? "/" + LANG + "/" : "/";
  var T = {
    ja: { like: "いいね", liked: "いいね済み", save: "保存", saved: "保存済み", share: "この家を送る", copy: "リンクをコピー", copied: "コピーしました", mail: "メール", more: "ほかのアプリで送る（Instagram・メッセージなど）",
      tabLike: "いいね", tabSave: "保存", emptyLike: "まだいいねした家はありません。物件の写真の右上にある ♡ を押すと、ここに並びます。", emptySave: "まだ保存した家はありません。物件の写真の右上にある しおり を押すと、ここに並びます。",
      remove: "外す", toSave: "保存に移す", note: "この一覧は、いま使っているこの端末のブラウザにだけ記録されます。ほかの人には見えません。別のスマホやパソコンには出ないので、送りたいときは物件ページの「この家を送る」を使ってください。", mailBody: "古民家帖で見つけた家です。" },
    en: { like: "Like", liked: "Liked", save: "Save", saved: "Saved", share: "Share this house", copy: "Copy link", copied: "Copied", mail: "Email", more: "Other apps (Instagram, Messages…)",
      tabLike: "Liked", tabSave: "Saved", emptyLike: "No liked houses yet. Tap the ♡ on a house photo and it will show up here.", emptySave: "No saved houses yet. Tap the bookmark on a house photo and it will show up here.",
      remove: "Remove", toSave: "Move to Saved", note: "This list is kept only in this browser on this device. Nobody else can see it, and it won't appear on your other phone or computer. To send a house to someone, use “Share this house” on its page.", mailBody: "A house I found on Kominkacho:" },
    "zh-hant": { like: "喜歡", liked: "已喜歡", save: "收藏", saved: "已收藏", share: "分享這間房子", copy: "複製連結", copied: "已複製", mail: "電子郵件", more: "其他應用程式（Instagram、訊息等）",
      tabLike: "喜歡", tabSave: "收藏", emptyLike: "還沒有喜歡的房子。點一下物件照片右上角的 ♡，就會出現在這裡。", emptySave: "還沒有收藏的房子。點一下物件照片右上角的書籤，就會出現在這裡。",
      remove: "移除", toSave: "移到收藏", note: "這份清單只保存在這台裝置的瀏覽器裡，別人看不到，也不會出現在您的其他手機或電腦上。想傳給別人時，請用物件頁面上的「分享這間房子」。", mailBody: "我在古民家帖找到的房子：" },
    fi: { like: "Tykkää", liked: "Tykätty", save: "Tallenna", saved: "Tallennettu", share: "Jaa tämä talo", copy: "Kopioi linkki", copied: "Kopioitu", mail: "Sähköposti", more: "Muut sovellukset (Instagram, viestit…)",
      tabLike: "Tykätyt", tabSave: "Tallennetut", emptyLike: "Et ole vielä tykännyt yhdestäkään talosta. Napauta talon kuvan ♡-merkkiä, niin se tulee tähän.", emptySave: "Et ole vielä tallentanut taloja. Napauta talon kuvan kirjanmerkkiä, niin se tulee tähän.",
      remove: "Poista", toSave: "Siirrä tallennettuihin", note: "Lista säilyy vain tämän laitteen selaimessa. Muut eivät näe sitä, eikä se näy toisella puhelimella tai tietokoneella. Jos haluat lähettää talon jollekulle, käytä talon sivun ”Jaa tämä talo” -painiketta.", mailBody: "Talo, jonka löysin Kominkachosta:" }
  }[LANG];

  var KEY = "kominkacho_fav_v1";
  function load() { try { var d = JSON.parse(localStorage.getItem(KEY)); if (d && d.like && d.save) return d; } catch (x) {} return { like: {}, save: {} }; }
  function store(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (x) {} }
  var D = load();

  var ICON = {
    like: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7.5-4.6-9.6-9.3C1 8.4 3 5 6.4 5c2 0 3.3 1.1 4 2.3h3.2C14.3 6.1 15.6 5 17.6 5 21 5 23 8.4 21.6 11.7 19.5 16.4 12 21 12 21z"/></svg>',
    save: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12v18l-6-4.5L6 21z"/></svg>'
  };
  var css = ".fv{position:absolute;top:8px;right:8px;display:flex;gap:6px;z-index:2}.card .pic{position:relative}" +
    ".fv button,.fa button.fb{display:inline-flex;align-items:center;justify-content:center;border:0;cursor:pointer;font:inherit}" +
    ".fv button{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,.92);box-shadow:0 1px 4px rgba(0,0,0,.25)}" +
    ".fv svg,.fa svg{width:20px;height:20px;fill:none;stroke:#2a2621;stroke-width:2;stroke-linejoin:round}" +
    ".fv button.on.like svg,.fa .like.on svg{fill:#d0453a;stroke:#d0453a}.fv button.on.save svg,.fa .save.on svg{fill:#2a2621}" +
    ".fa{margin:14px 0 4px;display:flex;flex-wrap:wrap;gap:8px;align-items:center}" +
    ".fa button.fb{gap:6px;border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:99px;padding:7px 16px;font-size:14px}" +
    ".fa button.fb.on{border-color:var(--ink)}" +
    ".fs{margin:4px 0 8px}.fs .t{font-size:13px;color:var(--ink2);margin:6px 0 2px}.fs .btns{margin:4px 0}.fs button.btn{font:inherit;font-size:14px;cursor:pointer}" +
    ".ftab{display:flex;gap:8px;margin:18px 0 4px}.ftab button{font:inherit;font-size:15px;border:1px solid var(--line);background:#fff;border-radius:99px;padding:6px 18px;cursor:pointer}.ftab button.on{background:var(--ink);color:#fff;border-color:var(--ink)}" +
    ".fitem{position:relative}.fitem .fx{display:flex;gap:8px;padding:0 14px 14px;flex-wrap:wrap}.fitem .fx button{font:inherit;font-size:13px;border:1px solid var(--line);background:#fff;border-radius:99px;padding:4px 12px;cursor:pointer}" +
    ".fnote{font-size:13px;color:var(--ink2)}.fempty{color:var(--ink2);margin:20px 0 40px}";
  var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);

  function pidOf(path) { var m = (path || "").match(/\/p\/([^\/]+)\/?$/); return m ? m[1] : null; }
  function txt(el) { return el ? el.textContent.replace(/\s+/g, " ").trim() : ""; }
  function path(u) { try { return new URL(u, location.href).pathname; } catch (x) { return u; } }

  function count(kind, id, d) {
    try {
      var body = JSON.stringify({ id: id, kind: kind, d: d, lang: LANG });
      if (navigator.sendBeacon) navigator.sendBeacon("/api/react", new Blob([body], { type: "text/plain" }));
      else fetch("/api/react", { method: "POST", body: body, keepalive: true });
    } catch (x) {}
  }
  function toggle(kind, id, snap) {
    D = load();
    if (D[kind][id]) { delete D[kind][id]; count(kind, id, -1); } else { snap.ts = Date.now(); D[kind][id] = snap; count(kind, id, 1); }
    store(D); paint();
  }
  function paint() {
    document.querySelectorAll("[data-fv]").forEach(function (b) {
      var on = !!D[b.dataset.fv][b.dataset.id];
      b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
      var lab = b.dataset.fv === "like" ? (on ? T.liked : T.like) : (on ? T.saved : T.save);
      b.title = lab; b.setAttribute("aria-label", lab);
      var s = b.querySelector("span"); if (s) s.textContent = lab;
    });
  }
  function btn(kind, id, snap, withText) {
    var b = document.createElement("button");
    b.type = "button"; b.className = (withText ? "fb " : "") + kind; b.dataset.fv = kind; b.dataset.id = id;
    b.innerHTML = ICON[kind] + (withText ? "<span></span>" : "");
    b.addEventListener("click", function (ev) { ev.preventDefault(); ev.stopPropagation(); toggle(kind, id, snap()); });
    return b;
  }

  // 一覧の物件カード：写真の右上に ♡ としおり
  function cardSnap(a) {
    return function () {
      var im = a.querySelector(".pic img");
      return { u: path(a.getAttribute("href")), t: txt(a.querySelector("h3")), l: txt(a.querySelector(".loc span")), m: txt(a.querySelector(".meta")), i: im ? path(im.getAttribute("src")) : "" };
    };
  }
  document.querySelectorAll("a.card").forEach(function (a) {
    var id = pidOf(path(a.getAttribute("href"))); var pic = a.querySelector(".pic");
    if (!id || !pic || a.closest("#saved")) return;
    var w = document.createElement("div"); w.className = "fv";
    w.appendChild(btn("like", id, cardSnap(a))); w.appendChild(btn("save", id, cardSnap(a)));
    pic.appendChild(w);
  });

  // 物件ページ：写真の下に いいね・保存 と 送るボタン
  var pid = pidOf(location.pathname), hero = document.querySelector(".pg-hero");
  if (pid && hero) {
    var h1 = document.querySelector("h1");
    var title = txt(h1);
    var snap = function () {
      var im = hero.querySelector(".pic img"), crumbs = document.querySelectorAll(".crumb a");
      return { u: location.pathname, t: title, l: "", m: txt(document.querySelector(".tiles .tile:nth-child(2) .v")), i: im ? path(im.getAttribute("src")) : "" };
    };
    var bar = document.createElement("div"); bar.className = "fa";
    bar.appendChild(btn("like", pid, snap, true)); bar.appendChild(btn("save", pid, snap, true));
    var url = location.origin + location.pathname, enc = encodeURIComponent(url), et = encodeURIComponent(title);
    var sh = document.createElement("div"); sh.className = "fs";
    var links = [
      ["Facebook", "https://www.facebook.com/sharer/sharer.php?u=" + enc],
      ["X", "https://twitter.com/intent/tweet?url=" + enc + "&text=" + et],
      ["LINE", "https://social-plugins.line.me/lineit/share?url=" + enc],
      [T.mail, "mailto:?subject=" + et + "&body=" + encodeURIComponent(T.mailBody + "\n" + title + "\n" + url)]
    ];
    sh.innerHTML = '<div class="t">' + T.share + '</div><div class="btns"></div>';
    var row = sh.querySelector(".btns");
    if (navigator.share) {
      var ns = document.createElement("button"); ns.type = "button"; ns.className = "btn"; ns.textContent = T.more;
      ns.onclick = function () { navigator.share({ title: title, url: url }).catch(function () {}); };
      row.appendChild(ns);
    }
    links.forEach(function (x) {
      var a = document.createElement("a"); a.className = "btn"; a.textContent = x[0]; a.href = x[1];
      if (x[1].indexOf("mailto:") !== 0) { a.target = "_blank"; a.rel = "noopener"; }
      row.appendChild(a);
    });
    var cp = document.createElement("button"); cp.type = "button"; cp.className = "btn"; cp.textContent = T.copy;
    cp.onclick = function () {
      var done = function () { cp.textContent = T.copied; setTimeout(function () { cp.textContent = T.copy; }, 1800); };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { prompt(T.copy, url); });
      else { prompt(T.copy, url); }
    };
    row.appendChild(cp);
    var after = hero.nextElementSibling && hero.nextElementSibling.classList.contains("credit") ? hero.nextElementSibling : hero;
    after.parentNode.insertBefore(sh, after.nextSibling);
    after.parentNode.insertBefore(bar, sh);
  }

  // 自分だけの一覧ページ（/saved/）
  var box = document.getElementById("saved");
  if (box) {
    var cur = location.hash === "#save" ? "save" : "like";
    var render = function () {
      D = load();
      var items = Object.keys(D[cur]).map(function (k) { return [k, D[cur][k]]; }).sort(function (a, b) { return (b[1].ts || 0) - (a[1].ts || 0); });
      var tabs = '<div class="ftab"><button type="button" data-t="like" class="' + (cur === "like" ? "on" : "") + '">♡ ' + T.tabLike + " (" + Object.keys(D.like).length + ')</button><button type="button" data-t="save" class="' + (cur === "save" ? "on" : "") + '">' + T.tabSave + " (" + Object.keys(D.save).length + ")</button></div>";
      var esc = function (s) { return String(s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
      var html = items.length ? '<div class="grid">' + items.map(function (it) {
        var s = it[1];
        return '<div class="card fitem"><a href="' + esc(s.u) + '" style="color:inherit;text-decoration:none"><div class="pic">' + (s.i ? '<img src="' + esc(s.i) + '" alt="" loading="lazy">' : "") + '</div><div class="bd">' +
          (s.l ? '<div class="loc"><span>' + esc(s.l) + "</span></div>" : "") + "<h3>" + esc(s.t) + '</h3><div class="meta">' + esc(s.m) + '</div></div></a><div class="fx">' +
          (cur === "like" && !D.save[it[0]] ? '<button type="button" data-mv="' + esc(it[0]) + '">' + T.toSave + "</button>" : "") +
          '<button type="button" data-rm="' + esc(it[0]) + '">' + T.remove + "</button></div></div>";
      }).join("") + "</div>" : '<p class="fempty">' + (cur === "like" ? T.emptyLike : T.emptySave) + "</p>";
      box.innerHTML = tabs + html + '<p class="fnote">' + T.note + "</p>";
      box.querySelectorAll("[data-t]").forEach(function (b) { b.onclick = function () { cur = b.dataset.t; history.replaceState(null, "", "#" + cur); render(); }; });
      box.querySelectorAll("[data-rm]").forEach(function (b) { b.onclick = function () { D = load(); if (D[cur][b.dataset.rm]) count(cur, b.dataset.rm, -1); delete D[cur][b.dataset.rm]; store(D); render(); }; });
      box.querySelectorAll("[data-mv]").forEach(function (b) { b.onclick = function () { D = load(); var s = D.like[b.dataset.mv]; if (s && !D.save[b.dataset.mv]) { s.ts = Date.now(); D.save[b.dataset.mv] = s; count("save", b.dataset.mv, 1); } store(D); render(); }; });
    };
    render();
  }

  paint();
  window.addEventListener("storage", function () { D = load(); paint(); });
})();
