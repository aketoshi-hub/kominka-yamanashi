"""多言語版（英語・中国語繁体字・フィンランド語ほか）を public/{lang}/ に作る。build.py の最後に呼ばれる。
言語は data/i18n/{lang}.json を足すだけで増える。数字（価格・面積・築年・電話）は元データから出し、訳文には持たせない。
訳のない物件は、その言語では出さない。
"""
from __future__ import annotations
import json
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
.sample{background:#fff7e0;border:1px solid #e8d49a;border-radius:10px;padding:8px 12px;font-size:13px;margin:14px 0 0}"""


def switcher(cur, path_for):
    items = [("ja", "日本語", path_for("ja"))] + [(k, L["label"], path_for(k)) for k, L in LANGS.items()]
    return '<div class="lang">' + "".join(f'<a class="{"on" if k == cur else ""}" href="{h}" hreflang="{k}">{e(lab)}</a>' for k, lab, h in items) + "</div>"


def hreflang_tags(path_for):
    return "".join(f'<link rel="alternate" hreflang="{"ja" if k == "ja" else LANGS[k]["html_lang"]}" href="{B.SITE_URL}{path_for(k)}">' for k in ["ja", *LANGS])


def page(lang, path, title, body, desc, path_for, extra_head="", scripts=""):
    L = LANGS[lang]
    u = L["ui"]
    full = f'{title} | {u["site"]}' if title != u["site"] else f'{u["site"]} | {u["tagline"]}'
    doc = f"""<!doctype html><html lang="{L["html_lang"]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full)}</title><meta name="description" content="{e(desc)}">{"" if B.PUBLIC else '<meta name="robots" content="noindex,nofollow">'}<link rel="canonical" href="{B.SITE_URL}/{lang}/{path.replace("index.html", "")}">
{hreflang_tags(path_for)}{B.FONTS}<style>{B.CSS}{CSS2}</style>{extra_head}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="/{lang}/">{e(u["site"])}<small>{e(u["tagline"])}</small></a>{switcher(lang, path_for)}</div></header>
<main class="wrap">{body}<p class="sample">{e(u["sample"].format(n=len([i for i in L["props"] if i in B.ids]), total=len(B.props)))}</p></main>
<footer><div class="wrap"><p>{e(u["not_official"])}</p><p>{e(u["footer"])}</p></div></footer>{scripts}</body></html>"""
    out = B.OUT / lang / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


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
    body = f'''<div class="crumb" style="margin-top:14px"><a href="/{lang}/">{e(u["nav_top"])}</a> › {e(name(L, p["pref"]))} › {e(name(L, p["muni"]))}</div>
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
<p style="font-size:12px;margin:8px 0 0;opacity:.9">{e(u["contact_note"])} {e(u["checked"])}: {e(p.get("checked") or src["checked"])}</p></section>'''
    page(lang, f'p/{p["id"]}/index.html', t["title"], body, t["eye"][:120], pf)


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
<h2>{e(u["list_title"])}</h2><div class="grid">{"".join(card(lang, p, t) for p, t in items)}</div>'''
        page(lang, "index.html", u["site"], body, u["hero_lead"][:150], pf)
    return len(LANGS)
