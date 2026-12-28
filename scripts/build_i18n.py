"""多言語版（英語・中国語繁体字・フィンランド語ほか）を public/{lang}/ に作る。build.py の最後に呼ばれる。
言語は data/i18n/{lang}.json を足すだけで増える。数字（価格・面積・築年・電話）は元データから出し、訳文には持たせない。
訳のない物件は、その言語では出さない。
"""
from __future__ import annotations
import json
import hashlib as _hl, pathlib as _pl
FAV_V = _hl.md5((_pl.Path(__file__).resolve().parent.parent / "site" / "static" / "fav.js").read_bytes()).hexdigest()[:8]
import re
from pathlib import Path
import build as B

e = B.e
B.ids = {p["id"] for p in B.props}
I18N = B.ROOT / "data" / "i18n"
LANGS = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted(I18N.glob("*.json"))} if I18N.exists() else {}
CSS2 = """.lang{display:flex;gap:6px;flex-wrap:wrap;font-size:13px;margin:8px 0 0}
.lang a{border:1px solid var(--line);border-radius:99px;padding:3px 10px;text-decoration:none;color:var(--ink);background:#fff}
.lang a.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.help{border:2px solid var(--ink);border-radius:14px;padding:16px 18px;margin:26px 0;background:#fff}.help h2{margin:0 0 6px;font-size:20px}
.btn.pri{background:var(--ink);color:#fff;border-color:var(--ink)}
.cf label{display:block;font-size:14px;font-weight:700;margin:14px 0 4px}.cf input[type=text],.cf input[type=email],.cf select,.cf textarea{width:100%;box-sizing:border-box;font:inherit;padding:9px 11px;border:1px solid var(--line);border-radius:10px;background:#fff}
.cf textarea{min-height:160px}.cf .ck{display:flex;gap:8px;align-items:flex-start;font-weight:400}.cf .ck input{margin-top:5px}.cf .hp{position:absolute;left:-9999px}
.cf button{margin-top:16px;font:inherit;font-weight:700;background:var(--ink);color:#fff;border:0;border-radius:99px;padding:10px 22px}.err{background:#fde8e1;border:1px solid #e0a08a;border-radius:10px;padding:10px 12px}
.svc{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}.svc div{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}.svc h3{margin:0 0 6px}
.sample{background:#fff7e0;border:1px solid #e8d49a;border-radius:10px;padding:8px 12px;font-size:13px;margin:14px 0 0}"""


def switcher(cur, path_for):
    items = [("ja", "日本語", path_for("ja"))] + [(k, L["label"], path_for(k)) for k, L in LANGS.items()]
    return '<div class="lang">' + "".join(f'<a class="{"on" if k == cur else ""}" href="{h}" hreflang="{k}">{e(lab)}</a>' for k, lab, h in items) + "</div>"


def hreflang_tags(path_for):
    # 海外から来た人で言語が合わないときは英語版へ（x-default）
    return "".join(f'<link rel="alternate" hreflang="{"ja" if k == "ja" else LANGS[k]["html_lang"]}" href="{B.SITE_URL}{path_for(k)}">' for k in ["ja", *LANGS]) + (f'<link rel="alternate" hreflang="x-default" href="{B.SITE_URL}{path_for("en")}">' if "en" in LANGS else "")


OG_LOCALE = {"en": "en_US", "zh-hant": "zh_TW", "fi": "fi_FI"}


def ld_tag(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def page(lang, path, title, body, desc, path_for, extra_head="", scripts="", image=None, ld=None, og_type="website"):
    L = LANGS[lang]
    u = L["ui"]
    full = f'{title} | {u["site"]}' if title != u["site"] else (f'{u["home_title"]} | {u["site"]}' if u.get("home_title") else f'{u["site"]} | {u["tagline"]}')
    url = f'{B.SITE_URL}/{lang}/{path.replace("index.html", "")}'
    if len(desc) > 155:
        desc = (desc[:155] if lang == "zh-hant" else desc[:155].rsplit(" ", 1)[0]) + "…"
    og = (f'<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="{e(u["site"])}"><meta property="og:locale" content="{OG_LOCALE.get(lang, "en_US")}">'
          + "".join(f'<meta property="og:locale:alternate" content="{v}">' for k, v in [("ja", "ja_JP"), *OG_LOCALE.items()] if k != lang)
          + (f'<meta property="og:image" content="{B.SITE_URL}/static/{image}"><meta name="twitter:card" content="summary_large_image">' if image else '<meta name="twitter:card" content="summary">')
          + (ld_tag(ld) if ld else ""))
    doc = f"""<!doctype html><html lang="{L["html_lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="46cc219b3c2d1e72a305c3f43a1577e7"/>
<title>{e(full)}</title><meta name="description" content="{e(desc)}">{"" if B.PUBLIC else '<meta name="robots" content="noindex,nofollow">'}<link rel="canonical" href="{url}">{og}
{hreflang_tags(path_for)}{B.FONTS}<style>{B.CSS}{CSS2}</style>{extra_head}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/{lang}/">{e(u["site"])}<small>{e(u["tagline"])}</small></a><nav class="g"><a href="/{lang}/">{e(u["nav_houses"])}</a><a href="/{lang}/services/">{e(u["nav_services"])}</a><a href="/{lang}/contact/">{e(u["nav_contact"])}</a><a href="/{lang}/saved/">♡ {e(u["nav_saved"])}</a></nav>{switcher(lang, path_for)}</div></header>
<main class="wrap">{body}<p class="sample">{e(u["sample"].format(n=len([i for i in L["props"] if i in B.ids]), total=len(B.props)))}</p></main>
<footer><div class="wrap"><p>{e(u["not_official"])}</p><p>{e(u["footer"])}</p></div></footer>{scripts}<script src="/static/fav.js?v={FAV_V}" defer></script></body></html>"""
    out = B.OUT / lang / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


def is_rent(p):
    return "賃" in p.get("deal", "") and "売" not in p.get("deal", "")


def pref_path(lang, pref):
    return f"/{lang}/prefecture/{B.PREF_SLUG[pref]}/"


def pref_nav(lang, items, cur=None):
    """訳のある物件がある県へのリンク（件数つき）。"""
    L = LANGS[lang]
    cnt = {}
    for p, _ in items:
        cnt[p["pref"]] = cnt.get(p["pref"], 0) + 1
    order = [pf for pf in B.PREFS if pf in cnt]
    return '<div class="chips" style="margin:6px 0 18px">' + "".join(
        f'<a class="chip" style="text-decoration:none;{"background:var(--ink);color:#fff" if pf == cur else ""}" href="{pref_path(lang, pf)}">{e(name(L, pf))} ({cnt[pf]})</a>' for pf in order) + "</div>"


def name(L, s):
    return L["names"].get(s, s)


def m2(L, v):
    return f'{v:,.0f} {L["ui"]["sqm"]}'


def card(lang, p, t):
    L = LANGS[lang]
    u = L["ui"]
    cl, cc = B.COND[p["cond"]]
    mp = B.main_photo(p)
    pic = f'<img src="/static/{mp["file"]}" alt="" loading="lazy">' if mp else B.house_svg(p)
    meta = " · ".join(x for x in [f'{u["floor"]} {m2(L, p["floor_area"])}' if p.get("floor_area") else "", f'{u["land"]} {m2(L, p["land_area"])}' if p.get("land_area") else ""] if x)
    return f'''<a class="card" href="/{lang}/p/{p["id"]}/"><div class="pic">{pic}</div><div class="bd"><div class="loc"><span>{e(name(L, p["muni"]))} · {e(t["place"])}</span>{B.pref_pill(p["pref"], name(L, p["pref"]))}</div>
<h3>{e(t["title"])}</h3><div class="meta"><span class="price">{e(t["price"])}</span></div><div class="meta">{e(meta)}</div>
<div class="chips"><span class="chip c" style="background:{cc}">{e(u["cond_" + str(p["cond"])])}</span><span class="chip">{e(u["set_" + p["setting"]])}</span>{f'<span class="chip rc">{e(u["reno_chip"])}</span>' if p["id"] in B.RENO and t.get("reno") else ""}</div></div></a>'''


def reno_section(lang, p, t):
    """施工後イメージ（改修案）。案A・B…の表示と、別案のイメージで正式な設計案ではない旨の赤枠を各言語で入れる。"""
    rs = B.RENO.get(p["id"])
    tr = t.get("reno")
    if not rs or not tr:
        return ""
    u = LANGS[lang]["ui"]
    rs = rs if isinstance(rs, list) else [rs]
    trs = tr if isinstance(tr, list) else [tr]
    out = ""
    for i, (r, x) in enumerate(zip(rs, trs)):
        L = "ABCDEFGH"[i]

        def cap(im):
            c = x["caps"].get(im["file"].rsplit("/", 1)[1], "")
            if im.get("plan"):
                return u["reno_plan"].format(L=L) + " " + c
            if im["caption"].startswith("改修の流れ"):
                return u["reno_process"].format(L=L) + " " + c
            return u["reno_cap"].format(L=L) + " " + c

        fig = lambda im, cls="wide": f'<figure class="{cls}{" plan" if im.get("plan") else ""}"><a class="lb" href="/static/{im["file"]}"><img src="/static/{im["file"]}" alt="{e(cap(im))}" loading="lazy"></a><figcaption>{e(cap(im))}</figcaption></figure>'
        pts = "".join(f'<div class="rp"><b>{e(a["no"])}</b><h3>{e(b["title"])}</h3><p>{e(b["text"])}</p></div>' for a, b in zip(r["points"], x["points"]))
        more = r["more"] + ([r["process"]] if r.get("process") else [])
        out += f'''<section class="reno"><div class="rl">{e(u["reno_label"].format(L=L))}</div>
<p class="rwarn">{e(u["reno_warn"])}</p><h2>{e(x["title"])}</h2><p class="sub">{e(x["sub"])}</p>
<div class="gal rg">{"".join(fig(im) for im in r["main"])}</div><p>{e(x["intro"])}</p><p class="use">{e(x["use"])}</p>
<div class="rps">{pts}</div><div class="gal rg">{"".join(fig(im) for im in more)}</div>
{f'<p class="rwarn">{e(u["reno_note"])}</p>' if i == len(rs) - 1 else ""}<p class="rnote">{e(u["reno_credit"])}</p></section>'''
    return out


def prop_page(lang, p, t):
    L = LANGS[lang]
    u = L["ui"]
    src = B.SOURCES[p["src"]]
    cl, cc = B.COND[p["cond"]]
    pf = lambda k: f"/p/{p['id']}/" if k == "ja" else (f"/{k}/p/{p['id']}/" if p["id"] in LANGS[k]["props"] else f"/{k}/")
    tiles = []

    def tile(k, v, sub=""):
        tiles.append(f'<div class="tile"><div class="k">{e(k)}</div><div class="v">{e(v)}{f"<small>{e(sub)}</small>" if sub else ""}</div></div>')
    tile(u["built"], t.get("built") or u["unknown"], f'{2026 - p["year"]} {u["years"]}' if p.get("year") else "")
    tile(u["price"], t["price"], u.get("deal_" + p["deal"], ""))
    if p.get("floor_area"):
        tile(u["floor"], m2(L, p["floor_area"]), f'{p["floor_area"] / 3.306:.0f} {u["tsubo"]}')
    if p.get("land_area"):
        tile(u["land"], m2(L, p["land_area"]), f'{p["land_area"] / 3.306:.0f} {u["tsubo"]}')
    tile(u["cond"], u["cond_" + str(p["cond"])])
    tile(u["setting"], u["set_" + p["setting"]], t.get("setting_note", ""))
    rows = "".join(f"<dt>{e(u[k])}</dt><dd>{e(t[k])}</dd>" for k in ["cond_note", "annex", "utilities", "access", "law", "hazard"] if t.get(k))
    feats = "".join(f"<li>{e(f)}</li>" for f in t.get("features", []))
    mp = B.main_photo(p)
    pic = f'<img src="/static/{mp["file"]}" alt="">' if mp else B.house_svg(p, 480, 270)
    d = B.photos_of(p)
    gal = ""
    if d and len(d["images"]) > 1:
        gal = '<div class="gal">' + "".join((f'<figure class="plan"><a class="lb" href="/static/{im["file"]}"><img src="/static/{im["file"]}" alt="{e(u["plan_cap"])}" loading="lazy"></a><figcaption>{e(u["plan_cap"])}</figcaption></figure>' if im.get("plan") else f'<figure><a class="lb" href="/static/{im["file"]}"><img src="/static/{im["file"]}" alt="" loading="lazy"></a></figure>') for im in sorted(d["images"], key=lambda im: bool(im.get("plan")))) + "</div>"
        gal += f'<p class="credit">{e(u["photo_credit"])} (<a href="{e(d["credit_url"])}" target="_blank" rel="noopener">{e(u["view_source"])}</a>)</p>'
    link = p.get("pdf") or p.get("url")
    tel = p.get("tel") or src["tel"]
    gmap = f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lng']}"
    body = f'''<div class="crumb" style="margin-top:14px"><a href="/{lang}/">{e(u["nav_top"])}</a> › <a href="{pref_path(lang, p["pref"])}">{e(name(L, p["pref"]))}</a> › {e(name(L, p["muni"]))}</div>
<section class="pg-hero"><div><div class="crumb">{e(name(L, p["pref"]))} · {e(name(L, p["muni"]))} · {e(t["place"])} · No. {e(re.sub(r"^(物件登録番号|物件番号|登録番号|No\.)\s*", "", p.get("src_no", "")))}</div>
<h1 style="font-size:28px">{e(t["title"])}</h1><div class="chips"><span class="chip c" style="background:{cc}">{e(u["cond_" + str(p["cond"])])}</span><span class="chip">{e(u["set_" + p["setting"]])}</span></div></div>
<div class="pic">{pic}</div></section>
<div class="tiles">{"".join(tiles)}</div>{gal}{reno_section(lang, p, t)}
<div class="eye"><div class="t">{e(u["eye"])}</div><p>{e(t["eye"])}</p></div>
{f'<h2>{e(u["features"])}</h2><ul class="feat">{feats}</ul>' if feats else ""}
<h2>{e(u["details"])}</h2><dl class="spec">{rows}</dl>
<div class="btns"><a class="btn" href="{gmap}" target="_blank" rel="noopener">{e(u["map"])}</a></div><p style="font-size:13px;color:var(--ink2)">{e(u["map_note"])}</p>
<section class="contact"><h2>{e(u["contact"])}</h2><p style="margin:0 0 6px">{e(t.get("office", ""))}<br><span style="font-size:13px;opacity:.85">{e(p.get("office") or src["office"])}</span></p>
{f'<div class="tel"><a href="tel:+81{tel.split("（")[0].replace("-", "")[1:]}">+81 {e(tel[1:])}</a></div>' if tel else ""}
<div class="btns"><a class="btn" href="{e(link)}" target="_blank" rel="noopener">{e(u["open_pdf"] if p.get("pdf") else u["open_page"])}</a></div>
<p style="font-size:13px;margin:6px 0 0">{e(u["jp_only"])} <a href="/{lang}/contact/?property={p["id"]}" style="color:#fff">{e(u["jp_only_link"])}</a></p>
<p style="font-size:12px;margin:8px 0 0;opacity:.9">{e(u["contact_note"])} {e(u["checked"])}: {e(p.get("checked") or src["checked"])}</p></section>'''
    body += f'''<section class="help"><h2>{e(u["help_title"])}</h2><p>{e(u["help_lead"])}</p>
<div class="btns"><a class="btn pri" href="/{lang}/contact/?property={p["id"]}&type=general">{e(u["btn_ask"])}</a><a class="btn pri" href="/{lang}/contact/?property={p["id"]}&type=visit">{e(u["btn_visit"])}</a><a class="btn" href="/{lang}/services/">{e(u["btn_services"])}</a></div></section>'''
    mp0 = B.main_photo(p)
    purl = f'{B.SITE_URL}/{lang}/p/{p["id"]}/'
    ld = {"@context": "https://schema.org", "@type": "RealEstateListing", "name": t["title"], "description": t["eye"], "url": purl, "inLanguage": L["html_lang"],
          "contentLocation": {"@type": "Place", "name": t.get("place", ""), "address": {"@type": "PostalAddress", "addressRegion": LANGS[lang]["names"].get(p.get("pref", ""), p.get("pref", "")), "addressCountry": "JP"},
                              **({"geo": {"@type": "GeoCoordinates", "latitude": p["lat"], "longitude": p["lng"]}} if p.get("lat") else {})},
          "isPartOf": {"@type": "WebSite", "name": u["site"], "url": f"{B.SITE_URL}/{lang}/"}}
    if mp0:
        ld["image"] = f'{B.SITE_URL}/static/{mp0["file"]}'
    if p.get("price"):
        ld["offers"] = {"@type": "Offer", "price": p["price"], "priceCurrency": "JPY"}
    ptitle = u["prop_rent" if is_rent(p) else "prop_sale"].format(title=t["title"], muni=name(L, p["muni"]), pref=name(L, p["pref"])) if u.get("prop_sale") else t["title"]
    page(lang, f'p/{p["id"]}/index.html', ptitle, body, t["eye"], pf, image=mp0["file"] if mp0 else None, ld=ld, og_type="article")


def build_all():
    props = {p["id"]: p for p in B.props}
    for lang, L in LANGS.items():
        u = L["ui"]
        items = [(props[i], t) for i, t in L["props"].items() if i in props]
        # 日本語版と同じ：固定の物件（data/pinned.json）を先頭に、あとは古い順
        items.sort(key=lambda it: B.top_key(it[0]["id"], it[0].get("year")))
        for p, t in items:
            prop_page(lang, p, t)
        pf = lambda k: "/" if k == "ja" else f"/{k}/"
        sp = B.site_photos()
        if sp:
            im0 = sp["images"][0]
            cover = f'''<section class="cover"><img src="/static/{im0["file"]}" alt="{e(u["cover_alt"])}"><div class="tx"><div class="nm">{e(u["site"])}</div><h1>{e(u["hero_title"])}</h1></div><div class="cr">{e(u["cover_note"])} <a href="{e(sp["credit_url"])}" target="_blank" rel="noopener">Nakamura Architects</a></div></section>'''
            proc = "".join(f'<figure><img src="/static/photos/_site/process/{i:02d}.jpg" alt="{e(a)}" loading="lazy"><figcaption><b>{i}</b>{e(a)}<span>{e(b)}</span></figcaption></figure>' for i, (a, b) in enumerate(u["steps"], 1))
            strip = f'''<h2>{e(u["case_title"])}</h2><p style="color:var(--ink2);margin-top:0">{e(u["case_lead"])}</p><div class="proc">{proc}</div><h3 style="margin:22px 0 0">{e(u["case_after"])}</h3><div class="strip">{"".join(f'<img src="/static/{im["file"]}" alt="" loading="lazy">' for im in sp["images"][1:5])}</div><p class="credit">{e(u["case_credit"])} (<a href="{e(sp["credit_url"])}" target="_blank" rel="noopener">{e(u["case_link"])}</a>)</p>'''
        else:
            cover, strip = f'<section class="hero"><h1>{e(u["hero_title"])}</h1></section>', ""
        body = f'''{cover}<section style="margin:26px 0 10px"><p style="max-width:720px">{e(u["hero_lead"])}</p></section>{strip}
<h2>{e(u.get("by_pref", ""))}</h2>{pref_nav(lang, items)}<h2>{e(u["list_title"])}</h2><div class="grid">{"".join(card(lang, p, t) for p, t in items)}</div>'''
        ld = {"@context": "https://schema.org", "@type": "WebSite", "name": u["site"], "url": f"{B.SITE_URL}/{lang}/", "inLanguage": L["html_lang"], "description": u["hero_lead"][:300],
              "publisher": {"@type": "Organization", "name": "MIRAI AGENCY INC.", "url": "https://www.mirai-agency.com/"}}
        page(lang, "index.html", u["site"], body, u.get("home_desc") or u["hero_lead"], pf, image=(sp["images"][0]["file"] if sp else None), ld=ld)
        support_pages(lang)
        pref_pages(lang, items)
    return len(LANGS)


def pref_pages(lang, items):
    """県ごとの一覧 /{lang}/prefecture/{slug}/。検索で「akiya ＋県名」に引っかかる受け皿。"""
    L = LANGS[lang]
    u = L["ui"]
    if not u.get("pref_title"):
        return
    for pf in {p["pref"] for p, _ in items}:
        its = [(p, t) for p, t in items if p["pref"] == pf]
        nm = name(L, pf)
        slug = B.PREF_SLUG[pf]
        path_for = lambda k, slug=slug: f"/{slug}/" if k == "ja" else (f"/{k}/prefecture/{slug}/" if any(LANGS[k]["props"].get(p["id"]) for p, _ in its) else f"/{k}/")
        body = f'''<div class="crumb" style="margin-top:14px"><a href="/{lang}/">{e(u["nav_top"])}</a> › {e(nm)}</div>
<h1 style="font-size:28px;margin:10px 0">{e(u["pref_h1"].format(pref=nm))}</h1><p style="max-width:720px">{e(u["pref_lead"].format(pref=nm, n=len(its)))}</p>
<div class="grid">{"".join(card(lang, p, t) for p, t in its)}</div><h2>{e(u["by_pref"])}</h2>{pref_nav(lang, items, pf)}'''
        ld = {"@context": "https://schema.org", "@type": "ItemList", "name": u["pref_title"].format(pref=nm), "inLanguage": L["html_lang"],
              "itemListElement": [{"@type": "ListItem", "position": i, "url": f'{B.SITE_URL}/{lang}/p/{p["id"]}/', "name": t["title"]} for i, (p, t) in enumerate(its, 1)]}
        mp = next((B.main_photo(p) for p, _ in its if B.main_photo(p)), None)
        page(lang, f"prefecture/{slug}/index.html", u["pref_title"].format(pref=nm), body, u["pref_desc"].format(pref=nm, n=len(its)), path_for, image=mp["file"] if mp else None, ld=ld)


CONTACT = json.loads((B.ROOT / "data" / "contact.json").read_text(encoding="utf-8")) if (B.ROOT / "data" / "contact.json").exists() else {"email": "support@kominkacho.com", "turnstile_sitekey": ""}


def support_pages(lang):
    """相談窓口（未来エージェンシー）：contact / thanks / services。日本語版はない。"""
    u = LANGS[lang]["ui"]
    pf = lambda sub: (lambda k: "/" if k == "ja" else f"/{k}/{sub}")
    mail = CONTACT["email"]
    key = CONTACT.get("turnstile_sitekey") or ""
    errs = "".join(f'<p class="err" data-e="{k}" hidden>{e(v)}</p>' for k, v in u["form_err"].items())
    opts = "".join(f'<option value="{k}">{e(v)}</option>' for k, v in u["types"].items())
    ts = f'<div class="cf-turnstile" data-sitekey="{e(key)}" style="margin-top:14px"></div>' if key else ""
    body = f'''<div class="prose"><h1 style="margin-top:28px">{e(u["contact_title"])}</h1><p>{e(u["contact_lead"])}</p>
<p style="font-size:14px;color:var(--ink2)">{e(u["contact_mail"])} <a href="mailto:{mail}">{mail}</a></p>{errs}
<form class="cf" method="post" action="/api/contact"><input type="hidden" name="lang" value="{lang}"><input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<label for="f-name">{e(u["f_name"])}</label><input id="f-name" type="text" name="name" required maxlength="200" autocomplete="name">
<label for="f-email">{e(u["f_email"])}</label><input id="f-email" type="email" name="email" required maxlength="200" autocomplete="email">
<label for="f-country">{e(u["f_country"])}</label><input id="f-country" type="text" name="country" maxlength="100" autocomplete="country-name">
<label for="f-type">{e(u["f_type"])}</label><select id="f-type" name="type">{opts}</select>
<label for="f-prop">{e(u["f_property"])}</label><input id="f-prop" type="text" name="property" maxlength="120" placeholder="{e(u["f_property_ph"])}">
<label for="f-msg">{e(u["f_message"])}</label><textarea id="f-msg" name="message" required maxlength="8000"></textarea>
<label class="ck"><input type="checkbox" name="consent" value="yes" required> <span>{e(u["f_consent"])}</span></label>{ts}
<button type="submit">{e(u["f_send"])}</button></form>
<p style="font-size:13px;color:var(--ink2);margin-top:18px">{e(u["contact_privacy"])}</p></div>'''
    js = """<script>(function(){var q=new URLSearchParams(location.search);var p=q.get('property');if(p)document.getElementById('f-prop').value=p;var t=q.get('type');if(t){var s=document.getElementById('f-type');for(var i=0;i<s.options.length;i++)if(s.options[i].value===t)s.value=t;}var er=q.get('error');if(er){var el=document.querySelector('.err[data-e="'+er+'"]')||document.querySelector('.err[data-e="send"]');if(el)el.hidden=false;}})();</script>"""
    if key:
        js += '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>'
    page(lang, "contact/index.html", u["contact_title"], body, u["contact_lead"][:150], pf("contact/"), scripts=js)
    page(lang, "contact/thanks/index.html", u["thanks_title"], f'<div class="prose"><h1 style="margin-top:28px">{e(u["thanks_title"])}</h1><p>{e(u["thanks_body"])}</p><p><a href="/{lang}/">{e(u["nav_houses"])}</a></p></div>', u["thanks_title"], pf("contact/thanks/"), extra_head='<meta name="robots" content="noindex">')
    svc = "".join(f'<div><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in u["svc_items"])
    body = f'''<div class="prose"><h1 style="margin-top:28px">{e(u["svc_title"])}</h1><p>{e(u["svc_lead"])}</p></div><div class="svc">{svc}</div>
<div class="prose"><p class="err" style="background:#fff7e0;border-color:#e8d49a">{e(u["svc_price_note"])}</p><div class="btns"><a class="btn pri" href="/{lang}/contact/?type=visit">{e(u["btn_visit"])}</a><a class="btn" href="/{lang}/contact/?type=online">{e(u["types"]["online"])}</a></div></div>'''
    page(lang, "services/index.html", u["svc_title"], body, u["svc_lead"][:150], pf("services/"))
    body = f'<div class="prose"><h1 style="margin-top:28px">{e(u["saved_title"])}</h1><p>{e(u["saved_lead"])}</p></div><div id="saved"><p class="fempty">…</p></div>'
    page(lang, "saved/index.html", u["saved_title"], body, u["saved_lead"], pf("saved/"), extra_head='<meta name="robots" content="noindex">')
