"""data/*.json から静的サイトを public/ に作る。

  python3 scripts/build.py             # 一般公開（検索に載せる）
  python3 scripts/build.py --private   # noindex
"""
from __future__ import annotations
import sys as _sys; _sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent)); import nearby

import html
import json
import hashlib as _hl, pathlib as _pl
FAV_V = _hl.md5((_pl.Path(__file__).resolve().parent.parent / "site" / "static" / "fav.js").read_bytes()).hexdigest()[:8]
import re
import shutil
import sys
import urllib.parse
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "public"
DATA = ROOT / "data"
SITE_URL = "https://kominkacho.com"
SITE_NAME = "古民家帖"
TAGLINE = "梁と柱で選ぶ、全国の古民家"
PUBLIC = "--private" not in sys.argv
TODAY = date.today().isoformat()
e = html.escape

props = json.load(open(DATA / "properties.json", encoding="utf-8"))
PH = json.load(open(DATA / "photos.json", encoding="utf-8")) if (DATA / "photos.json").exists() else {"site": {"images": []}, "props": {}}
OFF = json.load(open(DATA / "photos_off.json", encoding="utf-8")) if (DATA / "photos_off.json").exists() else {}


def photos_of(p):
    """削除要請が来たら data/photos_off.json に掲載元キーか物件IDを足せば消える"""
    if p["src"] in OFF.get("hide_sources", []) or p["id"] in OFF.get("hide_ids", []):
        return None
    d = PH["props"].get(p["id"])
    return d if d and d["images"] else None


def site_photos():
    if "site" in OFF.get("hide_sources", []):
        return None
    d = PH.get("site")
    return d if d and d.get("images") else None


def main_photo(p):
    d = photos_of(p)
    if not d:
        return None
    for im in d["images"]:
        if not im.get("plan"):
            return im
    return None
M = json.load(open(DATA / "munis.json", encoding="utf-8"))
SOURCES = dict(M["sources"])
# 都道府県ごとの設定。山梨は data/munis.json、ほかは data/prefs/<slug>.json を足すだけで増える
PREFS = {"山梨県": {
    "pref": "山梨県", "slug": "yamanashi", "regions": M["regions"], "munis": M["munis"], "center": [35.65, 138.6], "zoom": 9,
    "lead": "八ヶ岳の麓、甲府盆地、富士川沿い、富士山麓。養蚕の2階をもつ大きな農家と、甲州街道の宿場の家が多い。",
    "muni_intro": "全27市町村の空き家バンクの窓口をまとめた。数字は掲載中の古民家の件数。",
    "extra_note": '県の「やまなし空き古民家・レトロ建築バンク」にも県内各地の古民家が出る。<a href="https://www.pref.yamanashi.jp/ju-taisaku/oh_bank_list.html" target="_blank" rel="noopener">県の物件一覧</a>',
    "nobank": '山梨県がまとめた市町村空き家バンクの窓口一覧（2026年12月確認）に、{name}の掲載はありません。空き家を探すときは役場の移住・定住の担当へ直接たずねてください。',
    "nobank_url": "https://www.pref.yamanashi.jp/ju-taisaku/keikaku/akiyabankumadoguchi.html", "nobank_label": "県の窓口一覧",
    "desc": "山梨県で買える・借りられる古民家を市町村別に。県の古民家バンクと市町村の空き家バンクから、築年・梁と柱・傷み・災害区域を改修目線で整理。",
    "refs": [["市町村空き家バンク相談窓口（山梨県）", "https://www.pref.yamanashi.jp/ju-taisaku/keikaku/akiyabankumadoguchi.html"]],
}}
for _f in sorted((DATA / "prefs").glob("*.json")):
    _c = json.load(open(_f, encoding="utf-8"))
    PREFS[_c["pref"]] = _c
    SOURCES.update(_c.get("sources", {}))
PREF_SLUG = {k: v["slug"] for k, v in PREFS.items()}
REGION_OF = {(pf, m): r["name"] for pf, c in PREFS.items() for r in c["regions"] for m in r["munis"]}
# 位置がまだ付いていない物件（取り込み直後）は出さない
VERIFY = json.load(open(DATA / "verify.json", encoding="utf-8")) if (DATA / "verify.json").exists() else {}
# 元の掲載で成約・掲載終了・ページなしと確かめた物件は出さない
PINNED = json.load(open(DATA / "pinned.json", encoding="utf-8"))["ids"] if (DATA / "pinned.json").exists() else []


def top_key(pid, year):
    """トップの並び：固定の物件（data/pinned.json の順）→ 古い順"""
    return (PINNED.index(pid) if pid in PINNED else len(PINNED), year or 1990)


RENO = json.load(open(DATA / "renovation.json", encoding="utf-8")) if (DATA / "renovation.json").exists() else {}
MON = json.load(open(DATA / "monetize.json", encoding="utf-8")) if (DATA / "monetize.json").exists() else {}
HOLD = json.load(open(DATA / "hold.json", encoding="utf-8")) if (DATA / "hold.json").exists() else {}
# 商談中など、人が確かめて一時的に出さない物件は data/hold.json に理由つきで書く
props = [p for p in props if p.get("lat") and VERIFY.get(p["id"], {}).get("status") != "gone" and p["id"] not in HOLD]
JP = [("北海道・東北", ["北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県"]),
      ("関東", ["茨城県", "栃木県", "群馬県", "埼玉県", "千葉県", "東京都", "神奈川県"]),
      ("甲信越・北陸", ["山梨県", "長野県", "新潟県", "富山県", "石川県", "福井県"]),
      ("東海", ["静岡県", "愛知県", "岐阜県", "三重県"]),
      ("近畿", ["滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県"]),
      ("中国・四国", ["鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県", "香川県", "愛媛県", "高知県"]),
      ("九州・沖縄", ["福岡県", "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"])]


def muni_path(pref, name):
    return f'{PREF_SLUG[pref]}/{PREFS[pref]["munis"][name]["slug"]}/'

SETTING = {"village": "集落の中", "town": "町なか・旧街道", "field": "田園にひらけた", "woods": "林の中の一軒家"}
COND = {0: ("資料で確認", "#9a9285"), 1: ("手直しで住める", "#3d7a4f"), 2: ("部分的な修繕", "#c28a2c"), 3: ("大がかりな再生", "#a8432a")}


def era(y):
    if not y:
        return "古民家"
    if y < 1868:
        return "江戸"
    if y < 1912:
        return "明治"
    if y < 1926:
        return "大正"
    if y < 1945:
        return "昭和初期"
    return "昭和中期"


def title_of(p):
    return f"{era(p.get('year'))}の家" if p.get("year") else "古民家"


def age(y):
    return f"築約{2026 - y}年" if y else "築年不詳"


def house_svg(p, w=320, h=180):
    roof = p.get("roof", "")
    kaya = "茅" in roof
    western = "洋" in p.get("structure", "")
    big = (p.get("floor_area") or 0) > 280
    two = "2階" in p.get("floors", "") or "階と小屋裏" in p.get("floors", "")
    c = COND[p["cond"]][1]
    hue = {"village": "#e9e2d3", "town": "#e4dccd", "field": "#e6e7d2", "woods": "#dfe5d6"}[p["setting"]]
    bw = 210 if big else 170
    x0 = (w - bw) / 2
    base = 150
    wall_h = 62 if two else 44
    top = base - wall_h
    parts = [f'<rect width="{w}" height="{h}" fill="{hue}"/>',
             f'<path d="M0 {base+4} Q{w*0.3} {base-6} {w*0.55} {base+2} T{w} {base-2} V{h} H0Z" fill="#d6ccb8" opacity=".7"/>',
             f'<path d="M{w*0.05} {base-30} L{w*0.2} {base-78} L{w*0.36} {base-30}Z" fill="#cfc6b1" opacity=".55"/>' if p["setting"] != "town" else ""]
    parts.append(f'<rect x="{x0}" y="{top}" width="{bw}" height="{wall_h}" fill="#f7f3ea" stroke="#3a332b" stroke-width="2"/>')
    # 柱
    n = 6 if big else 5
    for i in range(1, n):
        xx = x0 + bw * i / n
        parts.append(f'<line x1="{xx}" y1="{top}" x2="{xx}" y2="{base}" stroke="#3a332b" stroke-width="2.2"/>')
    if two:
        parts.append(f'<line x1="{x0}" y1="{top + wall_h/2}" x2="{x0+bw}" y2="{top + wall_h/2}" stroke="#3a332b" stroke-width="2.6"/>')
    # 屋根
    ov = 22
    if kaya:
        parts.append(f'<path d="M{x0-ov} {top+4} L{w/2} {top-62} L{x0+bw+ov} {top+4}Z" fill="#8a7a5a" stroke="#3a332b" stroke-width="2"/>')
        parts.append(f'<path d="M{w/2-26} {top-42} L{w/2} {top-62} L{w/2+26} {top-42}" fill="none" stroke="#3a332b" stroke-width="2"/>')
    elif western:
        parts.append(f'<path d="M{x0-10} {top+2} L{x0+30} {top-34} L{x0+bw-30} {top-34} L{x0+bw+10} {top+2}Z" fill="#6f7b6e" stroke="#3a332b" stroke-width="2"/>')
    else:
        parts.append(f'<path d="M{x0-ov} {top+6} Q{w/2} {top-8} {x0+bw+ov} {top+6} L{x0+bw-18} {top-34} L{x0+18} {top-34}Z" fill="#4a4741" stroke="#3a332b" stroke-width="2"/>')
        parts.append(f'<line x1="{x0+14}" y1="{top-34}" x2="{x0+bw-14}" y2="{top-34}" stroke="#2a2621" stroke-width="5" stroke-linecap="round"/>')
    if p.get("annex") and "蔵" in p.get("annex", ""):
        kx = x0 + bw + 26 if x0 + bw + 70 < w else x0 - 70
        parts.append(f'<rect x="{kx}" y="{base-48}" width="40" height="48" fill="#fbf8f1" stroke="#3a332b" stroke-width="2"/>'
                     f'<path d="M{kx-6} {base-46} L{kx+20} {base-64} L{kx+46} {base-46}Z" fill="#4a4741" stroke="#3a332b" stroke-width="2"/>'
                     f'<rect x="{kx+14}" y="{base-38}" width="12" height="12" fill="#3a332b"/>')
    parts.append(f'<circle cx="{w-22}" cy="22" r="8" fill="{c}"/>')
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(p["muni"] + p["place"])}の家のイメージ図" preserveAspectRatio="xMidYMid slice">{"".join(parts)}</svg>'


CSS = """
:root{--bg:#fbf9f4;--bg2:#f2ede3;--ink:#2a2621;--ink2:#6b6358;--line:#e2dbcd;--acc:#a8432a;--acc2:#3d5a4a;--card:#fff}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Sans JP",system-ui,-apple-system,"Hiragino Sans",sans-serif;line-height:1.8;font-size:16px}
a{color:var(--acc2)}img,svg{max-width:100%;display:block}
.wrap{max-width:1080px;margin:0 auto;padding:0 16px}
.mincho,h1,h2,h3,.logo{font-family:"Shippori Mincho","Hiragino Mincho ProN","Yu Mincho",serif;font-weight:700;letter-spacing:.04em}
header.top{border-bottom:1px solid var(--line);background:var(--bg)}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:12px;padding-top:12px;padding-bottom:12px;flex-wrap:wrap}
.logo{font-size:22px;color:var(--ink);text-decoration:none}.logo small{display:block;font-family:"Noto Sans JP",sans-serif;font-weight:400;font-size:11px;color:var(--ink2);letter-spacing:.02em}
nav.g a{color:var(--ink);text-decoration:none;font-size:14px;margin-left:14px}
.badge-unof{display:inline-block;font-size:11px;border:1px solid var(--ink2);color:var(--ink2);border-radius:99px;padding:0 8px;margin-left:6px;vertical-align:2px}
.hero{padding:56px 0 36px}
.hero h1{font-size:clamp(28px,6vw,46px);line-height:1.35;margin:0 0 14px}
.hero p{max-width:640px;color:var(--ink2);margin:0}
.stats{display:flex;gap:28px;margin:26px 0 0;flex-wrap:wrap}.stats b{font-family:"Shippori Mincho",serif;font-size:30px;display:block;line-height:1.1}.stats span{font-size:12px;color:var(--ink2)}
.notice{background:var(--bg2);border-radius:10px;padding:10px 14px;font-size:13px;color:var(--ink2);margin:18px 0}
.qbox{margin:26px 0 0}.qbox input{width:100%;box-sizing:border-box;font:inherit;font-size:16px;padding:11px 14px;border:1px solid var(--line);border-radius:10px;background:#fff;color:var(--ink)}.qbox p{font-size:13px;color:var(--ink2);margin:8px 0 0}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:26px 0 8px}
.filters select{font:inherit;font-size:14px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:#fff;color:var(--ink)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px;margin:14px 0 40px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;text-decoration:none;color:inherit;display:flex;flex-direction:column;transition:transform .15s}
.card:hover{transform:translateY(-2px)}
.card .pic{aspect-ratio:16/9;overflow:hidden}.card .pic svg{width:100%;height:100%}
.card .bd{padding:12px 14px 14px;display:flex;flex-direction:column;gap:4px;flex:1}
.card .loc{font-size:12px;color:var(--ink2);display:flex;justify-content:space-between;align-items:center;gap:8px}.card .loc .pp{flex:none;color:#fff;border-radius:99px;padding:1px 10px;font-size:12px;line-height:1.6;font-weight:700;letter-spacing:.02em}.card h3{margin:0;font-size:18px;line-height:1.4}
.card .meta{font-size:13px;color:var(--ink2)}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;padding-top:6px}
.chip{font-size:11px;border-radius:99px;padding:1px 9px;background:var(--bg2);color:var(--ink)}
.chip.c{color:#fff}
.price{font-weight:700}
h2{font-size:24px;margin:44px 0 12px}
.regions{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.region{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px}
.region h3{margin:0 0 2px;font-size:18px}.region p{margin:0 0 8px;font-size:12px;color:var(--ink2)}
.region a{display:inline-block;font-size:14px;margin:0 10px 4px 0;text-decoration:none;color:var(--ink)}
.region a b{color:var(--acc)}
#map{height:420px;border-radius:14px;border:1px solid var(--line);margin:10px 0 0;z-index:0}
.pg-hero{display:grid;grid-template-columns:1.1fr 1fr;gap:28px;align-items:center;padding:30px 0 10px}
@media(max-width:760px){.pg-hero{grid-template-columns:1fr}}
.pg-hero .pic{border-radius:14px;overflow:hidden;border:1px solid var(--line);aspect-ratio:16/9}.pg-hero .pic svg{width:100%;height:100%}
.pg-hero h1{font-size:clamp(24px,5vw,36px);margin:4px 0 8px;line-height:1.35}
.crumb{font-size:12px;color:var(--ink2)}.crumb a{color:var(--ink2)}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:18px 0}
.tile{background:#fff;border:1px solid var(--line);border-radius:12px;padding:10px 12px}
.tile .k{font-size:11px;color:var(--ink2)}.tile .v{font-weight:700;line-height:1.45}.tile .v small{font-weight:400;font-size:12px;color:var(--ink2);display:block}
.eye{background:#fff;border-left:4px solid var(--acc);border-radius:0 12px 12px 0;padding:16px 18px;margin:18px 0}
.eye .t{font-size:12px;color:var(--acc);font-weight:700;letter-spacing:.08em}
.eye p{margin:6px 0 0;font-family:"Shippori Mincho",serif;font-size:17px;line-height:1.9}
dl.spec{display:grid;grid-template-columns:150px 1fr;margin:0;border-top:1px solid var(--line)}
dl.spec dt,dl.spec dd{padding:10px 0;border-bottom:1px solid var(--line);margin:0}
dl.spec dt{font-size:13px;color:var(--ink2)}
@media(max-width:560px){dl.spec{grid-template-columns:1fr}dl.spec dt{border-bottom:0;padding-bottom:0}}
.meter{display:flex;gap:4px;margin-top:4px}.meter i{flex:1;height:7px;border-radius:4px;background:var(--line)}.meter i.on{background:var(--acc2)}
ul.feat{padding-left:1.2em;margin:6px 0}
.contact{background:var(--acc2);color:#fff;border-radius:14px;padding:18px;margin:26px 0}
.contact a{color:#fff}.contact h2{margin:0 0 6px;font-size:20px;color:#fff}
.contact .tel{font-size:22px;font-weight:700;font-family:"Shippori Mincho",serif}
.linknote{font-size:13px;margin:10px 0 0;padding-left:1.2em;opacity:.95}.linknote li{margin:3px 0}
.btns{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.btn{display:inline-block;border:1px solid var(--line);background:#fff;color:var(--ink);text-decoration:none;border-radius:99px;padding:6px 14px;font-size:14px}
.contact .btn{border-color:#fff;color:var(--ink)}
#mini{height:320px;border-radius:12px;border:1px solid var(--line);z-index:0}
footer{border-top:1px solid var(--line);margin-top:60px;padding:26px 0 40px;font-size:12px;color:var(--ink2)}
footer a{color:var(--ink2)}
.prose{max-width:720px}.prose h2{font-size:22px}.prose p,.prose li{font-size:16px}
.card .pic img,.pg-hero .pic img{width:100%;height:100%;object-fit:cover}
.credit{font-size:12px;color:var(--ink2);margin:6px 0 0}.credit a{color:var(--ink2)}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:8px}
.gal a{display:block;cursor:zoom-in}.lb-main{display:block;cursor:zoom-in}
.lbx{position:fixed;inset:0;z-index:9999;background:#0e0c0a;display:none;flex-direction:column;color:#fff;touch-action:pan-x}
.lbx.on{display:flex}
.lbx .tr{flex:1;display:flex;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;-webkit-overflow-scrolling:touch}
.lbx .tr::-webkit-scrollbar{display:none}
.lbx .sl{flex:0 0 100%;scroll-snap-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:8px}
.lbx .sl img{max-width:100%;max-height:calc(100vh - 120px);object-fit:contain;border-radius:4px;background:#fff1}
.lbx .sl p{font-size:13px;opacity:.85;margin:8px 0 0;min-height:1.4em;text-align:center}
.lbx .bar{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;font-size:14px}
.lbx button{background:none;border:0;color:#fff;font-size:26px;line-height:1;cursor:pointer;padding:6px 10px}
.lbx .nv{position:absolute;top:50%;transform:translateY(-50%);background:rgba(0,0,0,.35);border-radius:50%;width:48px;height:48px;font-size:22px}
.lbx .pv{left:10px}.lbx .nx{right:10px}
.lbx .hint{font-size:12px;opacity:.6;text-align:center;padding:0 0 14px}
@media(hover:none){.lbx .nv{display:none}}
.gal figure{margin:0}.gal img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:8px;border:1px solid var(--line);background:#fff}
.reno{margin:34px 0 10px;padding:22px 18px;border:1px solid var(--line);border-radius:16px;background:#fbf7ef}
.reno .rl{display:inline-block;font-size:12px;letter-spacing:.08em;background:#2b2520;color:#fff;border-radius:99px;padding:3px 12px}
.reno h2{margin:12px 0 4px;line-height:1.45}.reno .sub{margin:0 0 14px;color:var(--ink2)}.reno .use{font-size:14px;color:var(--ink2)}
.reno .rg{grid-template-columns:1fr;gap:14px;margin:14px 0}.reno .rg img{aspect-ratio:4/3}
.reno .rps{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));margin:18px 0}
.reno .rp{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px}.reno .rp b{font-size:22px;color:#a0662f}.reno .rp h3{font-size:16px;margin:4px 0 6px;line-height:1.5}.reno .rp p{margin:0;font-size:14px}
.reno .rwarn{margin:12px 0;padding:10px 14px;border:2px solid #b5562b;border-radius:10px;background:#fff;color:#7a3317;font-size:15px;font-weight:700;line-height:1.6}
.reno .rnote{font-size:12px;color:var(--ink2);margin:10px 0 0}.chip.rc{background:#2b2520;color:#fff}
.adbox{margin:28px 0;padding:10px;border:1px dashed #d8d0c2;border-radius:10px;min-height:120px}.adl{font-size:11px;color:var(--ink2);margin-bottom:4px}
.refer{margin:28px 0;padding:16px 18px;border:1px solid #e3dccf;border-radius:14px;background:#fff}.refer h2{margin-top:0;font-size:18px}.refer .pr{font-size:11px;border:1px solid var(--ink2);color:var(--ink2);border-radius:4px;padding:0 5px;margin-left:8px;vertical-align:middle;font-family:sans-serif}.refer ul{list-style:none;padding:0;margin:0}.refer li{padding:8px 0;border-bottom:1px solid #f0ebe2}.refer li a{font-weight:600}.refer li span{display:block;font-size:13px;color:var(--ink2)}.refer p{font-size:12px;color:var(--ink2);margin:10px 0 0}
.gal figure.plan{grid-column:1/-1}.gal figure.plan img{aspect-ratio:auto;object-fit:contain;max-height:640px}
.gal figcaption{font-size:12px;color:var(--ink2);margin-top:2px}
.cover{position:relative;border-radius:18px;overflow:hidden;margin:18px 0 0;min-height:440px;display:flex;align-items:flex-end;background:#2a2621}
.cover img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cover::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.05) 30%,rgba(0,0,0,.62))}
.cover .tx{position:relative;z-index:1;color:#fff;padding:28px 30px 30px;text-shadow:0 2px 14px rgba(0,0,0,.45)}
.cover .nm{font-family:"Shippori Mincho",serif;font-size:15px;letter-spacing:.3em;opacity:.95}
.cover h1{color:#fff;font-size:clamp(30px,6.4vw,54px);line-height:1.3;margin:6px 0 8px}
.cover p{margin:0;font-size:15px;opacity:.95}
.cover .cr{position:absolute;right:12px;bottom:8px;z-index:1;font-size:10px;color:rgba(255,255,255,.8)}.cover .cr a{color:rgba(255,255,255,.8)}
@media(max-width:640px){.cover{min-height:380px}.cover .tx{padding:20px}}
.prefs{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.prefs .region span{display:inline-block;font-size:14px;margin:0 10px 4px 0;color:#b7aea0}
.strip{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:14px 0 0}
.strip img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px}
@media(max-width:640px){.strip{grid-template-columns:repeat(2,1fr)}}
.proc{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0 0}
.proc figure{margin:0}
.proc img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:10px;display:block}
.proc figcaption{font-size:13px;font-weight:600;margin-top:6px;line-height:1.5}
.proc figcaption b{display:inline-block;width:20px;height:20px;line-height:20px;text-align:center;border-radius:50%;background:var(--ink);color:#fff;font-size:11px;margin-right:6px}
.proc figcaption span{display:block;font-weight:400;color:var(--ink2);font-size:12px}
@media(max-width:640px){.proc{grid-template-columns:repeat(2,1fr)}}
.empty{background:#fff;border:1px dashed var(--line);border-radius:14px;padding:18px;color:var(--ink2)}
"""
CSS += nearby.CSS

FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Shippori+Mincho:wght@700&display=swap" rel="stylesheet">'


LANG_NAV = ""
I18N_IDS = {}  # 言語 → 訳のある物件ID（日本語ページの hreflang と sitemap 用）
if (ROOT / "data" / "i18n").exists():
    _lj = {f.stem: json.load(open(f, encoding="utf-8")) for f in sorted((ROOT / "data" / "i18n").glob("*.json"))}
    I18N_IDS = {k: (v["html_lang"], set(v["props"])) for k, v in _lj.items()}
    _ls = [(k, v["label"]) for k, v in _lj.items()]
    LANG_NAV = '<div class="lang" style="display:flex;gap:6px;flex-wrap:wrap;font-size:13px;margin:6px 0 0"><span style="border:1px solid var(--ink);background:var(--ink);color:#fff;border-radius:99px;padding:3px 10px">日本語</span>' + "".join(f'<a href="/{k}/" hreflang="{k}" style="border:1px solid var(--line);border-radius:99px;padding:3px 10px;text-decoration:none;color:var(--ink);background:#fff">{lab}</a>' for k, lab in _ls) + "</div>"


def page(path, title, body, desc, depth, extra_head="", scripts="", image=None):
    rel = "../" * depth
    full_title = f"{title}｜{SITE_NAME}" if title != SITE_NAME else f"{SITE_NAME}｜{TAGLINE}"
    robots = "" if PUBLIC else '<meta name="robots" content="noindex,nofollow">'
    canon = SITE_URL + "/" + path.replace("index.html", "")
    sub = path.replace("index.html", "")
    m = re.match(r"p/([^/]+)/$", sub)
    alts = [(hl, f"{SITE_URL}/{k}/" + (f"p/{m.group(1)}/" if m else "")) for k, (hl, ids) in I18N_IDS.items() if sub == "" or (m and m.group(1) in ids)]
    mp_ = re.match(r"([a-z-]+)/$", sub)
    if mp_ and not alts:
        pf_ = next((pf for pf, c in PREFS.items() if c["slug"] == mp_.group(1)), None)
        if pf_:
            alts = [(hl, f"{SITE_URL}/{k}/prefecture/{mp_.group(1)}/") for k, (hl, ids) in I18N_IDS.items() if any(p["pref"] == pf_ and p["id"] in ids for p in props)]
    if alts:
        extra_head = f'<link rel="alternate" hreflang="ja" href="{canon}">' + "".join(f'<link rel="alternate" hreflang="{hl}" href="{u}">' for hl, u in alts) + f'<link rel="alternate" hreflang="x-default" href="{alts[0][1] if alts[0][0] == "en" else dict(alts).get("en", canon)}">' + extra_head
    doc = f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="p:domain_verify" content="46cc219b3c2d1e72a305c3f43a1577e7"/>
<title>{e(full_title)}</title><meta name="description" content="{e(desc)}">{robots}
<link rel="canonical" href="{canon}"><meta property="og:title" content="{e(full_title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:site_name" content="{SITE_NAME}"><meta property="og:locale" content="ja_JP">{f'<meta property="og:image" content="{SITE_URL}/static/{image}"><meta name="twitter:card" content="summary_large_image">' if image else ""}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%232a2621'/%3E%3Cpath d='M4 16L16 6l12 10' stroke='%23fbf9f4' stroke-width='3' fill='none'/%3E%3Cpath d='M9 15v11M16 15v11M23 15v11' stroke='%23fbf9f4' stroke-width='2.5'/%3E%3C/svg%3E">
{FONTS}<style>{CSS}</style>{extra_head}{(f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={e(MON["adsense_client"])}" crossorigin="anonymous"></script>' if MON.get("adsense_client") else "")}</head><body>
<header class="top"><div class="wrap"><a class="logo" href="{rel or './'}">{SITE_NAME}<small>{TAGLINE}</small></a>
<nav class="g"><a href="{rel}#list">物件</a><a href="{rel}#area">都道府県</a><a href="{rel}guide/">古民家の見方</a><a href="{rel}about/">このサイトについて</a><a href="{rel}saved/">♡ 保存リスト</a></nav>{LANG_NAV}</div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">
<p>{SITE_NAME}は、全国の自治体が公開している空き家バンク等の情報から古民家だけを選び、改修する人の目で整理したサイトです。自治体が運営するものではありません。物件の申込・内覧・契約は、各物件ページにある窓口（県・市町村）へ。このサイトでは物件のお問い合わせを受け付けていません。</p>
<p>掲載情報は確認日時点のものです。契約済み・掲載終了になっている場合や、内容が変わっている場合があります。必ず元の窓口で最新の情報を確かめてください。</p>
<p>運営：未来エージェンシー株式会社・一級建築士事務所 有限会社ATA企画　｜　<a href="{rel}about/">このサイトについて</a>　｜　<a href="{rel}partners/">空き家バンクご担当の方へ</a>　｜　<a href="{rel}policy/">プライバシーと広告</a>　｜　地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院</a></p>
</div></footer>{scripts}<script src="{rel}static/fav.js?v={FAV_V}" defer></script></body></html>"""
    out = OUT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")


def ad_slot(where):
    """広告枠。monetize.json の adsense_client と slots[where] が入っているときだけ出す（写真・間取りより前には置かない）"""
    cl, sl = MON.get("adsense_client", ""), MON.get("slots", {}).get(where, "")
    if not (cl and sl):
        return ""
    return f'<aside class="adbox"><div class="adl">広告</div><ins class="adsbygoogle" style="display:block" data-ad-client="{e(cl)}" data-ad-slot="{e(sl)}" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({{}});</script></aside>'


def refer_box(p, rel):
    """紹介リンク枠（PR）。url が空のものは出さない"""
    ls = [x for x in MON.get("links", []) if x.get("url")]
    if not ls:
        return ""
    items = "".join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener sponsored">{e(x["label"])}</a><span>{e(x.get("desc", ""))}</span></li>' for x in ls)
    return f'<section class="refer"><h2>この家を検討するときに<span class="pr">PR</span></h2><ul>{items}</ul><p>外部サービスへの紹介リンクです。申し込みがあると{SITE_NAME}に紹介料が入ることがあります。物件そのものの問い合わせは上の窓口へ。<a href="{rel}policy/">広告と紹介リンクについて</a></p></section>'


# 一覧カードの都道府県バッジの色（県ごと）
PREF_COLOR = {"山梨県": "#7b4fa0", "長野県": "#2f7d4f", "京都府": "#a33b3b", "東京都": "#3b5ba3", "静岡県": "#c8701e", "埼玉県": "#c4567a",
              "愛知県": "#23807f", "広島県": "#b5462b", "岡山県": "#a07a12", "北海道": "#2f86bd", "大阪府": "#7a5a3a", "奈良県": "#5a7a2a", "千葉県": "#4a4a8c", "群馬県": "#8a3d6b", "岐阜県": "#3f6f4f", "兵庫県": "#6b4f9e", "鳥取県": "#b0602a", "新潟県": "#2f7d8c", "富山県": "#4f6fa8", "石川県": "#9c4a3a", "福井県": "#3d7a6a", "滋賀県": "#2e6aa0", "和歌山県": "#b8862b", "三重県": "#5f7f3a", "島根県": "#3f6b8a", "山口県": "#a8452e", "徳島県": "#3a7d5c", "香川県": "#b0703a", "愛媛県": "#c06a1f", "高知県": "#2a6f8f", "福岡県": "#b04a5a", "佐賀県": "#4a7a3a", "長崎県": "#3a6ea5", "熊本県": "#a0522d", "大分県": "#2f7a7a", "宮崎県": "#c0803a", "鹿児島県": "#9a4a2a", "栃木県": "#5a6f9a", "茨城県": "#3a7a9a", "福島県": "#8a5a3a", "山形県": "#7a6a2a", "秋田県": "#2a6a7a", "宮城県": "#3a5a8a", "岩手県": "#6a4a2a", "青森県": "#8a2a3a"}


def pref_pill(pref, label=None):
    return f'<span class="pp" style="background:{PREF_COLOR.get(pref, "#666")}">{e(label or pref)}</span>'


def card(p, rel):
    cl, cc = COND[p["cond"]]
    price = f'<span class="price">{e(p["price_text"])}</span>' if p.get("price") else '<span>価格は窓口で確認</span>'
    fa = f'延床{p["floor_area"]:.0f}㎡' if p.get("floor_area") else ""
    la = f'敷地{p["land_area"]:.0f}㎡' if p.get("land_area") else ""
    meta = " ・ ".join(x for x in [fa, la] if x)
    return f'''<a class="card" href="{rel}p/{p["id"]}/" data-region="{e(REGION_OF[(p["pref"], p["muni"])])}" data-pref="{e(p["pref"])}" data-cond="{p["cond"]}" data-setting="{p["setting"]}" data-price="{p.get("price") or ""}" data-year="{p.get("year") or ""}" data-q="{e(" ".join([p["pref"], REGION_OF[(p["pref"], p["muni"])], p["muni"], p["place"], p.get("setting_note", ""), p.get("roof", ""), " ".join(p.get("features", []))]))}">
<div class="pic">{(f'<img src="{rel}static/{mp["file"]}" alt="{e(p["muni"]+p["place"])}の家" loading="lazy">' if (mp := main_photo(p)) else house_svg(p))}</div><div class="bd"><div class="loc"><span>{e(p["muni"])} {e(p["place"])}</span>{pref_pill(p["pref"])}</div>
<h3>{e(era(p.get("year")))}{"" if not p.get("year") else "の家"} <small style="font-size:13px;font-weight:400">{e(age(p.get("year")))}</small></h3>
<div class="meta">{price}　{e(meta)}</div>
<div class="chips"><span class="chip c" style="background:{cc}">{cl}</span><span class="chip">{SETTING[p["setting"]]}</span>{'<span class="chip">蔵あり</span>' if "蔵" in p.get("annex","") or "倉" in p.get("annex","") else ""}{'<span class="chip">茅葺き</span>' if "茅" in p.get("roof","") else ""}{'<span class="chip">平屋</span>' if "平屋" in p.get("floors","") else ""}{'<span class="chip rc">施工後イメージあり</span>' if p["id"] in RENO else ""}</div></div></a>'''


RENO_NOTE = '<p class="rwarn">※間取り図（改修計画図）と完成イメージは、すべて別案のイメージで、正式な設計案ではありません。実際の物件の写真でもありません。物件の状態や費用は、元の掲載と窓口で確かめてください。</p>'


def reno_cap(im, L):
    c = im["caption"]
    if im.get("plan"):
        return f"改修計画図・案{L}" + c.replace("改修計画図", "", 1)
    if c.startswith("改修の流れ"):
        return c.replace("イメージ：", f"イメージ（案{L}）：", 1)
    return f"施工後イメージ{L}：{c}"


def reno_section(p, rel):
    rs = RENO.get(p["id"])
    if not rs:
        return ""
    rs = rs if isinstance(rs, list) else [rs]
    return "".join(reno_one(r, rel, "ABCDEFGH"[i], i == 0, i == len(rs) - 1) for i, r in enumerate(rs))


def reno_one(r, rel, L, first, last):
    fig = lambda im, cls="": f'<figure class="{cls}"><a class="lb" href="{rel}static/{im["file"]}" data-cap="{e(reno_cap(im, L))}"><img src="{rel}static/{im["file"]}" alt="{e(reno_cap(im, L))}" loading="lazy"></a><figcaption>{e(reno_cap(im, L))}</figcaption></figure>'
    pts = "".join(f'<div class="rp"><b>{e(x["no"])}</b><h3>{e(x["title"])}</h3><p>{e(x["text"])}</p></div>' for x in r["points"])
    return f'''<section class="reno"{' id="reno"' if first else ""}><div class="rl">施工後イメージ{L}（改修案）</div>
<p class="rwarn">ここに載せた間取り図（改修計画図）と完成イメージは、すべて別案のイメージです。正式な設計案ではありません。</p>
<h2>{e(r["title"])}</h2><p class="sub">{e(r["sub"])}</p>
<div class="gal rg">{"".join(fig(im, "wide") for im in r["main"])}</div>
<p>{e(r["intro"])}</p><p class="use">{e(r["use"])}</p>
<div class="rps">{pts}</div>
<div class="gal rg">{"".join(fig(im, "wide" + (" plan" if im.get("plan") else "")) for im in r["more"])}{fig(r["process"], "wide") if r.get("process") else ""}</div>
{RENO_NOTE if last else ""}<p class="rnote">{e(r.get("credit", ""))}</p></section>'''


def hazard_url(p):
    return f"https://disaportal.gsi.go.jp/maps/?ll={p['lat']},{p['lng']}&z=15&base=pale&vs=c1j0l0u0t0h0z0"


def gsearch(p, what):
    return f"https://www.google.com/maps/search/{urllib.parse.quote(what)}/@{p['lat']},{p['lng']},14z"


def credit_line(p, rel):
    d = photos_of(p)
    return f'<p class="credit">{e(d["credit"])}（<a href="{e(d["credit_url"])}" target="_blank" rel="noopener">元の掲載を見る</a>）</p>'


def gallery(p, rel):
    d = photos_of(p)
    if not d or len(d["images"]) < 2:
        return ""
    items = "".join(f'<figure{' class="plan"' if im.get("plan") else ''}><a class="lb" href="{rel}static/{im["file"]}" data-cap="{e(im.get("caption") or ("間取り図" if im.get("plan") else ""))}"><img src="{rel}static/{im["file"]}" alt="{e(im.get("caption") or "写真")}" loading="lazy"></a>{f"<figcaption>{e(im["caption"])}</figcaption>" if im.get("caption") else ("<figcaption>間取り図</figcaption>" if im.get("plan") else "")}</figure>' for im in sorted(d["images"], key=lambda im: bool(im.get("plan"))))
    return f'<h2>写真</h2><div class="gal">{items}</div>{credit_line(p, rel)}'


def build_property(p):
    nb_html, nb_marks = nearby.render(p["lat"], p["lng"])
    nb_js_call = nearby.JS + f"(m,{nb_marks});"
    src = SOURCES[p["src"]]
    rel = "../../"
    cl, cc = COND[p["cond"]]
    tiles = []

    def tile(k, v, sub=""):
        tiles.append(f'<div class="tile"><div class="k">{k}</div><div class="v">{v}{f"<small>{sub}</small>" if sub else ""}</div></div>')
    tile("建てられた時期", e(p["built"]), e(age(p.get("year"))) if p.get("year") else "")
    tile("価格", e(p["price_text"]), e(p["deal"]))
    if p.get("floor_area"):
        tile("延床面積", f'{p["floor_area"]:.0f}㎡', f'約{p["floor_area"]/3.306:.0f}坪')
    if p.get("land_area"):
        tile("敷地面積", f'{p["land_area"]:.0f}㎡', f'約{p["land_area"]/3.306:.0f}坪')
    tile("建物の状態", f'<span style="color:{cc}">{cl}</span>')
    tile("まわりの環境", SETTING[p["setting"]], e(p.get("setting_note", "")))

    ease = p.get("ease", 0)
    meter = "".join(f'<i class="{"on" if i < ease else ""}"></i>' for i in range(5))
    rows = []

    def row(k, v):
        if v:
            rows.append(f"<dt>{k}</dt><dd>{v}</dd>")
    row("構造", e(p["structure"]))
    row("屋根", e(p.get("roof", "")))
    row("階数", e(p.get("floors", "")))
    row("間取り", e(p.get("rooms", "")))
    row("梁・柱・造り", e(p.get("beams", "")))
    row("状態の詳しいところ", e(p.get("cond_note", "")))
    row("改装のしやすさ", (f'<div class="meter">{meter}</div>' if ease else "") + e(p.get("ease_note", "")))
    row("付属の建物・土地", e(p.get("annex", "")))
    row("敷地のメモ", e(p.get("land_note", "")))
    row("設備", e(p.get("utilities", "")))
    row("道・交通", e(p.get("access", "")))
    row("法規のメモ", e(p.get("law", "")))
    row("災害の区域", e(p.get("hazard", "")) + f'<br><a href="{hazard_url(p)}" target="_blank" rel="noopener">重ねるハザードマップでこの付近を見る（国土地理院）</a>')
    feats = "".join(f"<li>{e(f)}</li>" for f in p.get("features", []))
    src_link = p.get("pdf") or p.get("url")
    src_label = ("県の物件資料（PDF）を開く" if p.get("src") == "pref" else "物件資料（PDF）を開く") if p.get("pdf") else "元の掲載ページを開く"
    sno = p.get("src_no", "")
    sno_txt = f"（{sno}）" if sno and not sno.startswith("ページID") else ""
    if p.get("pdf"):
        first = f"「{src_label}」を押すと、{src['name']}がこの物件について出している資料{sno_txt}がPDFで別のタブに開きます。写真や間取り図の原本はこちらです。"
    else:
        first = f"「{src_label}」を押すと、{src['name']}にあるこの物件のページ{sno_txt}が別のタブで開きます。写真や間取りの原本、最新の状況はこちらで見られます。"
    if sno_txt:
        first += f"窓口に問い合わせるときは、この番号{sno_txt}を伝えると話が早いです。"
    src_note = f"<li>{e(first)}</li><li>{e('「' + src['name'] + '」を押すと、掲載元の空き家バンクのトップが開きます。同じ地域のほかの物件も探せます。')}</li>"
    office, otel, how = p.get("office") or src["office"], p.get("tel") or src["tel"], p.get("how") or src["how"]
    mtel = otel.split("（")[0].split(" ")[0].replace("-", "")
    gmap = f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lng']}"
    near = "".join(f'<a class="btn" href="{gsearch(p, w)}" target="_blank" rel="noopener">{w}</a>' for w in ["スーパー", "コンビニ", "病院", "小学校", "駅", "温泉", "ホームセンター"])
    body = f'''<div class="crumb"><a href="{rel}">トップ</a> › <a href="{rel}{PREF_SLUG[p["pref"]]}/">{e(p["pref"])}</a> › <a href="{rel}{muni_path(p["pref"], p["muni"])}">{e(p["muni"])}</a> › {e(p["place"])}</div>
<section class="pg-hero"><div><div class="crumb">{e(p["pref"])} {e(REGION_OF[(p["pref"], p["muni"])])}エリア ・ 掲載元：{e(src["name"])} {e(p["src_no"])}</div>
<h1>{e(p["muni"])} {e(p["place"])}の<br>{e(title_of(p))}</h1>
<div class="chips"><span class="chip c" style="background:{cc}">{cl}</span><span class="chip">{SETTING[p["setting"]]}</span>{"".join(f'<span class="chip">{e(x)}</span>' for x in (["蔵あり"] if "蔵" in p.get("annex","") or "倉" in p.get("annex","") else []) + (["茅葺き"] if "茅" in p.get("roof","") else []))}</div></div>
<div class="pic">{(f'<a class="lb-main" href="{rel}static/{mp["file"]}"><img src="{rel}static/{mp["file"]}" alt="{e(p["muni"]+p["place"])}の家の写真"></a>' if (mp := main_photo(p)) else house_svg(p, 480, 270))}</div></section>
{credit_line(p, rel) if main_photo(p) else '<p style="font-size:12px;color:var(--ink2);margin:4px 0 0">絵はイメージです。実際の写真は元の掲載ページでご覧ください。</p>'}
<div class="tiles">{"".join(tiles)}</div>
{gallery(p, rel)}
<div class="eye"><div class="t">改修目線の見立て</div><p>{e(p["eye"])}</p></div>
{reno_section(p, rel)}
{f'<h2>この家の見どころ</h2><ul class="feat">{feats}</ul>' if feats else ""}
<h2>家と土地のこと</h2><dl class="spec">{"".join(rows)}</dl>
<h2>まわりの暮らし</h2><div id="mini"></div>
<div class="btns" style="margin-top:10px"><a class="btn" href="{gmap}" target="_blank" rel="noopener">Googleマップで見る（おおよその場所）</a></div>
<p style="font-size:13px;color:var(--ink2)">{e(p.get("loc_note") or "赤い円は地区（大字）の中心で、物件の場所そのものではありません。距離はそこからの直線距離なので、道のりはもう少し長くなります。")}一覧をタップすると地図がその場所に寄ります。</p>
{nb_html}
<p class="nb-note">施設の情報：© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors{"、国土数値情報（医療機関）国土交通省" if nearby.has_ksj() else ""}。閉店や新しい店が反映されていないことがあります。</p>
<div class="btns">{near}</div>
<section class="contact"><h2>この物件の問い合わせ先</h2>
<p style="margin:0 0 6px">{e(office)}</p>{f'<div class="tel"><a href="tel:{mtel}">{e(otel)}</a></div>' if otel else ""}
<p style="font-size:14px;margin:8px 0">{e(how)}</p>
<ul class="linknote">{src_note}</ul>
<div class="btns"><a class="btn" href="{e(src_link)}" target="_blank" rel="noopener">{src_label}</a><a class="btn" href="{e(src["url"])}" target="_blank" rel="noopener">{e(src["name"])}</a></div>
<p style="font-size:12px;margin:8px 0 0;opacity:.9">このサイトでは物件の問い合わせを受け付けていません。最新の状況（契約済みかどうか、価格、内覧の条件）は上の窓口で確かめてください。情報確認日：{e(p.get("checked") or src["checked"])}</p></section>
{refer_box(p, rel)}{ad_slot("property")}'''
    head = f'<link rel="stylesheet" href="{rel}static/leaflet/leaflet.css">'
    scripts = f'''<script src="{rel}static/leaflet/leaflet.js"></script><script>
var m=L.map('mini',{{scrollWheelZoom:false}}).setView([{p["lat"]},{p["lng"]}],13);
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank">国土地理院</a>'}}).addTo(m);
L.circle([{p["lat"]},{p["lng"]}],{{radius:600,color:'#a8432a',fillOpacity:.12}}).addTo(m);
{nb_js_call}
</script>
<div class="lbx" id="lbx" role="dialog" aria-label="写真"><div class="bar"><span id="lbn"></span><button id="lbc" aria-label="閉じる">✕</button></div><div class="tr" id="lbt"></div><button class="nv pv" id="lbp" aria-label="前の写真">‹</button><button class="nv nx" id="lbq" aria-label="次の写真">›</button><div class="hint">左右にスワイプ、または ‹ › で次の写真</div></div>
<script>
(function(){{var as=[].slice.call(document.querySelectorAll('.gal a.lb'));var mn=document.querySelector('a.lb-main');
if(!as.length&&!mn)return;if(!as.length)as=[mn];
var bx=document.getElementById('lbx'),tr=document.getElementById('lbt'),n=document.getElementById('lbn');
as.forEach(function(a){{var d=document.createElement('div');d.className='sl';var im=document.createElement('img');im.dataset.src=a.getAttribute('href');im.alt=a.dataset.cap||'写真';var p=document.createElement('p');p.textContent=a.dataset.cap||'';d.appendChild(im);d.appendChild(p);tr.appendChild(d);}});
var sl=tr.children;function cur(){{return Math.round(tr.scrollLeft/tr.clientWidth)}}
function load(i){{[i-1,i,i+1,i+2].forEach(function(k){{var im=sl[k]&&sl[k].firstChild;if(im&&!im.src)im.src=im.dataset.src;}});}}
function upd(){{var i=cur();n.textContent=(i+1)+' / '+sl.length;load(i);}}
function go(i){{i=Math.max(0,Math.min(sl.length-1,i));tr.scrollTo({{left:i*tr.clientWidth,behavior:'smooth'}});}}
function open(i){{bx.classList.add('on');document.body.style.overflow='hidden';load(i);tr.scrollLeft=i*tr.clientWidth;upd();history.pushState({{lb:1}},'');}}
function close(){{if(!bx.classList.contains('on'))return;bx.classList.remove('on');document.body.style.overflow='';}}
as.forEach(function(a,i){{a.addEventListener('click',function(ev){{ev.preventDefault();open(i);}});}});
if(mn&&as[0]!==mn)mn.addEventListener('click',function(ev){{ev.preventDefault();var h=mn.getAttribute('href'),k=0;as.forEach(function(a,i){{if(a.getAttribute('href')===h)k=i;}});open(k);}});
tr.addEventListener('scroll',function(){{clearTimeout(tr._t);tr._t=setTimeout(upd,60);}});
document.getElementById('lbc').onclick=function(){{history.back();}};
document.getElementById('lbp').onclick=function(){{go(cur()-1)}};document.getElementById('lbq').onclick=function(){{go(cur()+1)}};
window.addEventListener('popstate',close);
document.addEventListener('keydown',function(ev){{if(!bx.classList.contains('on'))return;if(ev.key==='Escape')history.back();if(ev.key==='ArrowRight')go(cur()+1);if(ev.key==='ArrowLeft')go(cur()-1);}});
window.addEventListener('resize',function(){{if(bx.classList.contains('on'))tr.scrollLeft=cur()*tr.clientWidth;}});
}})();
</script>'''
    desc = f'{p["muni"]}{p["place"]}、{p["built"]}の古民家。{p["price_text"]}。{p["eye"][:60]}…'
    _mp = main_photo(p)
    page(f'p/{p["id"]}/index.html', f'{p["muni"]}{p["place"]}の{title_of(p)}', body, desc, 2, head, scripts, image=_mp["file"] if _mp else None)


def build_muni(pref, name):
    c = PREFS[pref]
    mi = c["munis"][name]
    rel = "../../"
    items = [p for p in props if p["muni"] == name and p["pref"] == pref]
    cards = "".join(card(p, rel) for p in items) or f'<div class="empty">いま{SITE_NAME}で紹介できる古民家はありません。古民家はほかの空き家と一緒に、市町村の空き家バンクに出ることがあります。下の窓口で直接たずねてみてください。</div>'
    if mi.get("tel"):
        lnote = (f"下のボタンを押すと、{mi['url_label'].replace('で探す', '')}が別のタブで開きます。{name}の物件は、そこで市町村を選ぶと一覧で出ます。"
                 if mi.get("url_label") else f"下のボタンを押すと、{name}の空き家バンクのページが別のタブで開きます。登録されている物件の一覧や、利用の申し込み方法が載っています。")
        link = f'<p style="font-size:13px;margin:10px 0 0">{e(lnote)}</p><div class="btns"><a class="btn" href="{e(mi["url"])}" target="_blank" rel="noopener">{e(mi.get("url_label") or name + "の空き家バンクを開く")}</a></div>' if mi.get("url") else ""
        bank = f'''<section class="contact"><h2>{e(name)}の空き家の窓口（公式）</h2><p style="margin:0">{e(mi.get("bank",""))}　{e(mi.get("office",""))}</p>
<div class="tel"><a href="tel:{mi["tel"].split("（")[0].split(" ")[0].replace("-","")}">{e(mi["tel"])}</a></div>{f'<p style="font-size:14px;margin:6px 0 0">{e(mi["note"])}</p>' if mi.get("note") else ""}
{link}</section>'''
    else:
        bank = f'<section class="contact"><h2>{e(name)}の空き家の窓口</h2><p style="margin:0">{e(c["nobank"].format(name=name))}</p><div class="btns"><a class="btn" href="{e(c["nobank_url"])}" target="_blank" rel="noopener">{e(c["nobank_label"])}</a></div></section>'
    body = f'''<div class="crumb" style="margin-top:24px"><a href="{rel}">トップ</a> › <a href="{rel}{c["slug"]}/">{e(pref)}</a> › {e(name)}</div>
<h1 style="font-size:32px;margin:6px 0">{e(name)}の古民家</h1><p style="color:var(--ink2);margin:0">{len(items)}件を掲載中（{TODAY}時点）</p>
<div class="grid">{cards}</div>{bank}
<p style="font-size:13px;color:var(--ink2)">{c["extra_note"]}</p>'''
    page(f'{muni_path(pref, name)}index.html', f'{pref}{name}の古民家', body, f'{name}で買える・借りられる古民家（空き家バンク等の公開情報から）と、{name}の空き家バンクの窓口。', 2)


def filters_html(region_opts):
    return f'''<div class="qbox"><input id="f-q" type="search" placeholder="地名で探す（例：松本、美山、檜原）" aria-label="地名で探す"><p id="f-none" hidden>その言葉に合う古民家は、いま掲載がありません。市町村名や地区名、「茅葺」などでも探せます。</p></div><div class="filters"><select id="f-region"><option value="">{region_opts[0]}</option>{region_opts[1]}</select>
<select id="f-cond"><option value="">建物の状態</option><option value="1">手直しで住める</option><option value="2">部分的な修繕</option><option value="3">大がかりな再生</option></select>
<select id="f-set"><option value="">まわりの環境</option>{"".join(f'<option value="{k}">{v}</option>' for k, v in SETTING.items())}</select>
<select id="f-age"><option value="">建てられた時期</option><option value="1868">江戸</option><option value="1926">大正まで</option><option value="1945">戦前まで</option></select>
<select id="f-price"><option value="">価格</option><option value="500">500万円以下</option><option value="1000">1,000万円以下</option><option value="ask">価格は窓口で確認</option></select></div>'''


def map_script(rel, items, center, zoom, key):
    pts = json.dumps([[p["lat"], p["lng"], p["id"], f'{p["muni"]}{p["place"]}・{title_of(p)}', COND[p["cond"]][1]] for p in items], ensure_ascii=False)
    return f'''<script src="{rel}static/leaflet/leaflet.js"></script><script>
var P={pts};var m=L.map('map',{{scrollWheelZoom:false}}).setView([{center[0]},{center[1]}],{zoom});
L.tileLayer('https://cyberjapandata.gsi.go.jp/xyz/pale/{{z}}/{{x}}/{{y}}.png',{{maxZoom:18,attribution:'<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank">国土地理院</a>'}}).addTo(m);
P.forEach(function(p){{L.circleMarker([p[0],p[1]],{{radius:8,color:'#2a2621',weight:1.5,fillColor:p[4],fillOpacity:.9}}).bindPopup('<a href="{rel}p/'+p[2]+'/">'+p[3]+'</a>').addTo(m)}});
var sel=['f-region','f-cond','f-set','f-age','f-price'].map(function(i){{return document.getElementById(i)}});
var qi=document.getElementById('f-q'),none=document.getElementById('f-none');
function f(){{var q=(qi.value||'').trim().split(/[\\s　]+/).filter(Boolean),n=0;var r=sel[0].value,c=sel[1].value,s=sel[2].value,a=sel[3].value,pr=sel[4].value;
document.querySelectorAll('#grid .card').forEach(function(el){{var d=el.dataset,ok=true;
if(r&&d.{key}!==r)ok=false;if(c&&d.cond!==c)ok=false;if(s&&d.setting!==s)ok=false;
if(a&&!(d.year&&+d.year<+a))ok=false;q.forEach(function(w){{if((d.q||'').indexOf(w)<0)ok=false}});if(ok)n++;if(pr==='ask'&&d.price)ok=false;if(pr&&pr!=='ask'&&!(d.price&&+d.price<=+pr))ok=false;
el.style.display=ok?'':'none'}});none.hidden=!(q.length&&!n)}}
sel.forEach(function(s){{s.addEventListener('change',f)}});qi.addEventListener('input',f);
</script>'''


def build_index():
    rel = ""
    n_old = sum(1 for p in props if p.get("year") and p["year"] < 1930)
    prefs_with = sorted({p["pref"] for p in props})
    props_sorted = sorted(props, key=lambda p: top_key(p["id"], p.get("year")))
    for pid in PINNED:
        if pid not in {p["id"] for p in props}:
            print("注意：トップ固定の物件が掲載から外れている（元の掲載の終了など）。外すかあけさんに聞く:", pid)
    cards = "".join(card(p, rel) for p in props_sorted)
    pref_blocks = ""
    for area, ps in JP:
        links = ""
        for pf in ps:
            c = sum(1 for p in props if p["pref"] == pf)
            links += f'<a href="{PREF_SLUG[pf]}/">{e(pf)} <b>{c}</b></a>' if pf in PREF_SLUG else f'<span>{e(pf)}</span>'
        pref_blocks += f'<div class="region"><h3>{e(area)}</h3>{links}</div>'
    sp = site_photos()
    cover = ""
    strip = ""
    if sp:
        im0 = sp["images"][0]
        cover = f'''<section class="cover"><img src="static/{im0["file"]}" alt="再生された古民家（イメージ）"><div class="tx"><div class="nm">{SITE_NAME}<span style="font-size:11px;letter-spacing:.1em;margin-left:8px;opacity:.85">こみんかちょう</span></div><h1>太い梁と柱が残る家を、<br>全国から探す。</h1><p>空き家バンクに眠る古民家を、改修する人の目で並べ直す。</p></div><div class="cr">写真はイメージ：<a href="{e(sp["credit_url"])}" target="_blank" rel="noopener">中村建築設計工房・八ヶ岳</a></div></section>'''
        steps = [("改修前", "戦後に手を入れられた外観。外から見ると、古民家には見えない"), ("はがしてみる", "白壁の下から、明治の家の柱と板壁が出てきた"), ("梁を見せる", "壁を取り払うと、太い梁がそのまま残っていた"), ("骨組みで残す", "骨組みだけを残して洗い、傷んだところを補修")]
        proc = "".join(f'<figure><img src="static/photos/_site/process/{i:02d}.jpg" alt="{e(t)}" loading="lazy"><figcaption><b>{i}</b>{e(t)}<span>{e(d)}</span></figcaption></figure>' for i, (t, d) in enumerate(steps, 1))
        strip = '<h2>古民家は、こう生まれ変わる</h2><p style="color:var(--ink2);margin-top:0">白い外壁に覆われ、30年近く空き家だった明治26年築の民家。見た目はふつうの古い家でも、皮を一枚はがすと梁と柱が待っている。空き家バンクの写真を見るときは、この「下に何が残っているか」を想像してほしい。</p><div class="proc">' + proc + '</div><h3 style="margin:22px 0 0">そして、こうなった</h3><div class="strip">' + "".join(f'<img src="static/{im["file"]}" alt="再生された古民家の内部" loading="lazy">' for im in sp["images"][1:5]) + f'</div><p class="credit">{e(sp["credit"])}（<a href="{e(sp["credit_url"])}" target="_blank" rel="noopener">掲載ページ</a>）</p>'
    else:
        cover = f'<section class="hero"><h1>太い梁と柱が残る家を、<br>全国から探す。</h1></section>'
    pref_opts = "".join(f'<option value="{e(pf)}">{e(pf)}</option>' for pf in prefs_with)
    body = f'''{cover}<section class="hero" style="padding-top:34px">
<p>自治体の空き家バンクには、築100年を超える家がひっそり混ざっている。一覧は探しにくく、資料はPDFの奥。だから古民家だけを抜き出して、改修する人の目で並べ直した。築年、梁と柱、傷み具合、災害の区域、集落の中か一軒家か。買う前に知りたいことを先に書いておく。</p>
<div class="stats"><div><b>{len(props)}</b><span>掲載中の古民家</span></div><div><b>{n_old}</b><span>昭和初期より前の家</span></div><div><b>{len(prefs_with)}</b><span>都道府県</span></div></div>
<div class="notice">物件の申込・問い合わせは、各物件ページにある自治体の窓口へ。情報は{TODAY}時点で、すでに契約済みのこともあります。</div></section>
{strip}
<h2 id="area">都道府県から探す</h2><p style="color:var(--ink2);margin-top:0">山梨県から始めて、長野県、京都府、東京都と順に広げている。数字は掲載中の古民家の件数。</p>
<div class="prefs">{pref_blocks}</div>
<h2 id="list">いま出ている古民家</h2>
{filters_html(("すべての都道府県", pref_opts))}
<div class="grid" id="grid">{cards}</div>
{ad_slot("list")}
<h2>地図で見る</h2><div id="map"></div><p style="font-size:12px;color:var(--ink2)">点は地区（大字）の中心です。物件の正確な場所は元の窓口で確認してください。</p>
<h2>はじめての古民家なら</h2><p>見に行く前に読んでおくと、内覧で見るべき場所が変わる。<a href="guide/">古民家の見方 ― 改修する側から</a></p>'''
    head = '<link rel="stylesheet" href="static/leaflet/leaflet.css">'
    page("index.html", SITE_NAME, body, "全国の空き家バンクから、築100年級の古民家だけを選んで整理。築年・梁と柱・傷み・災害区域・集落の様子を、古民家を改修したい人の目で。問い合わせは各自治体の窓口へ。", 0, head, map_script(rel, props, (36.2, 138.3), 6, "pref"))


def build_pref(pref):
    c = PREFS[pref]
    rel = "../"
    items = sorted([p for p in props if p["pref"] == pref], key=lambda p: (p.get("year") or 1990))
    cards = "".join(card(p, rel) for p in items)
    regions = ""
    for r in c["regions"]:
        links = "".join(f'<a href="{rel}{muni_path(pref, m)}">{e(m)}{f" <b>{n}</b>" if (n := sum(1 for p in items if p["muni"] == m)) else ""}</a>' for m in r["munis"])
        regions += f'<div class="region"><h3>{e(r["name"])}</h3><p>{e(r["desc"])}</p>{links}</div>'
    reg_opts = "".join(f'<option value="{e(r["name"])}">{e(r["name"])}</option>' for r in c["regions"])
    body = f'''<div class="crumb" style="margin-top:24px"><a href="{rel}">トップ</a> › {e(pref)}</div>
<h1 style="font-size:34px;margin:6px 0">{e(pref)}の古民家</h1>
<p style="color:var(--ink2);margin:0">{len(items)}件を掲載中（{TODAY}時点）。{e(c["lead"])}</p>
<h2>市町村から探す</h2><p style="color:var(--ink2);margin-top:0">{e(c["muni_intro"])}</p>
<div class="regions">{regions}</div>
<h2 id="list">{e(pref)}でいま出ている古民家</h2>
{filters_html(("すべての地域", reg_opts))}
<div class="grid" id="grid">{cards}</div>
{ad_slot("list")}
<h2>地図で見る</h2><div id="map"></div>
<p style="font-size:13px;color:var(--ink2)">{c["extra_note"]}</p>'''
    head = f'<link rel="stylesheet" href="{rel}static/leaflet/leaflet.css">'
    page(f"{c['slug']}/index.html", f"{pref}の古民家", body, c["desc"], 1, head, map_script(rel, items, c["center"], c["zoom"], "region"))


def build_saved_page():
    """いいね・保存した家の一覧。中身は static/fav.js がこの端末のブラウザの記録から描く"""
    body = '<div class="crumb" style="margin-top:24px"><a href="../">トップ</a> › いいね・保存した家</div><h1 style="font-size:30px">いいね・保存した家</h1><p style="color:var(--ink2);margin:0">気になる家は ♡ いいね、本気で考える家は しおり で保存。ログインはいりません。</p><div id="saved"><p class="fempty">読み込み中…</p></div>'
    page("saved/index.html", "いいね・保存した家", body, "古民家帖でいいね・保存した家の一覧。この端末のブラウザにだけ記録されます。", 1, '<meta name="robots" content="noindex">')


def build_admin_page():
    """運営だけが見る いいね・保存の集計（/admin/、Cloudflare Access で守る。数字は /api/stats から）"""
    names = {p["id"]: [f'{p.get("place", "")} {title_of(p)}（{p["id"]}）', p.get("pref", ""), p.get("muni", "")] for p in props}
    js = json.dumps(names, ensure_ascii=False).replace("</", "<\\/")
    body = '''<h1 style="font-size:28px;margin-top:24px">いいね・保存の集計（運営用）</h1>
<p id="st" style="color:var(--ink2)">読み込み中…</p>
<div id="sum"></div><div id="daily"></div><div id="tbl"></div>
<style>.adm{border-collapse:collapse;width:100%;font-size:14px;margin:8px 0 28px}.adm th,.adm td{border-bottom:1px solid var(--line);padding:6px 4px;text-align:left}.adm td.n{text-align:right;font-variant-numeric:tabular-nums}.adm th{cursor:pointer;white-space:nowrap}.tot{display:flex;gap:16px;flex-wrap:wrap;margin:10px 0 20px}.tot div{border:1px solid var(--line);border-radius:8px;padding:10px 16px;background:#fff}.tot b{display:block;font-size:24px;font-weight:600}</style>
<script>
var NAMES = ''' + js + ''';
(function(){
function E(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
fetch("/api/stats",{credentials:"same-origin"}).then(function(r){return r.json().then(function(j){return [r.status,j]})}).then(function(a){
 var j=a[1];
 if(a[0]!==200){document.getElementById("st").textContent=j.error==="not_configured"?"まだ設定が終わっていません（Access の設定待ち）。":j.error==="forbidden"?"見る権限がありません。":"読み込めませんでした（"+(j.error||a[0])+"）";return}
 document.getElementById("st").textContent="ログイン中："+j.who+"　｜　直近7日＝"+j.since+" から今日まで（日本時間）";
 var M={};j.rows.forEach(function(r){var m=M[r.id]||(M[r.id]={id:r.id,like:0,save:0,lw:0,sw:0});if(r.kind==="like"){m.like=r.n;m.lw=r.w}else{m.save=r.n;m.sw=r.w}});
 var L=Object.keys(M).map(function(k){var m=M[k],n=NAMES[k]||["（掲載終了）"+k,"",""];m.t=n[0];m.pref=n[1];m.muni=n[2];return m});
 var T={like:0,save:0,lw:0,sw:0};L.forEach(function(m){T.like+=m.like;T.save+=m.save;T.lw+=m.lw;T.sw+=m.sw});
 var P={};L.forEach(function(m){var p=P[m.pref||"不明"]||(P[m.pref||"不明"]={like:0,save:0});p.like+=m.like;p.save+=m.save});
 var lg={};j.langs.forEach(function(r){lg[r.lang]=(lg[r.lang]||"")+(r.kind==="like"?" いいね":" 保存")+r.n});
 document.getElementById("sum").innerHTML='<div class="tot"><div>いいね（いま付いている数）<b>'+T.like+'</b>直近7日 '+(T.lw>=0?"+":"")+T.lw+'</div><div>保存<b>'+T.save+'</b>直近7日 '+(T.sw>=0?"+":"")+T.sw+'</div></div>'+
  '<h2 style="font-size:20px">県別</h2><table class="adm"><tr><th>県</th><th>いいね</th><th>保存</th></tr>'+Object.keys(P).sort(function(a,b){return (P[b].like+P[b].save)-(P[a].like+P[a].save)}).map(function(k){return '<tr><td>'+E(k)+'</td><td class="n">'+P[k].like+'</td><td class="n">'+P[k].save+'</td></tr>'}).join("")+'</table>'+
  '<p style="font-size:13px;color:var(--ink2)">言語別：'+Object.keys(lg).map(function(k){return E(k)+lg[k]}).join("　/　")+'</p>';
 var D={};j.daily.forEach(function(r){var d=D[r.day]||(D[r.day]={lu:0,ld:0,su:0,sd:0});if(r.kind==="like"){d.lu=r.up;d.ld=r.down}else{d.su=r.up;d.sd=r.down}});
 document.getElementById("daily").innerHTML='<h2 style="font-size:20px">日別（直近30日、押した／外した）</h2><table class="adm"><tr><th>日付</th><th>いいね</th><th>保存</th></tr>'+Object.keys(D).sort().reverse().map(function(k){var d=D[k];return '<tr><td>'+k+'</td><td class="n">+'+d.lu+' / -'+d.ld+'</td><td class="n">+'+d.su+' / -'+d.sd+'</td></tr>'}).join("")+'</table>';
 var key="save";
 function draw(){L.sort(function(a,b){return (b[key]-a[key])||(b.like+b.save-a.like-a.save)});
  document.getElementById("tbl").innerHTML='<h2 style="font-size:20px">物件ごと（見出しを押すと並べ替え）</h2><table class="adm"><tr><th>物件</th><th data-k="like">いいね</th><th data-k="lw">7日</th><th data-k="save">保存</th><th data-k="sw">7日</th></tr>'+L.map(function(m){return '<tr><td><a href="/p/'+E(m.id)+'/" target="_blank" rel="noopener">'+E(m.t)+'</a><br><small style="color:var(--ink2)">'+E(m.pref+" "+m.muni)+'</small></td><td class="n">'+m.like+'</td><td class="n">'+m.lw+'</td><td class="n">'+m.save+'</td><td class="n">'+m.sw+'</td></tr>'}).join("")+'</table>';
  document.querySelectorAll("#tbl th[data-k]").forEach(function(th){th.onclick=function(){key=th.dataset.k;draw()}})}
 draw();
}).catch(function(){document.getElementById("st").textContent="読み込めませんでした。"});
})();
</script>'''
    page("admin/index.html", "集計（運営用）", body, "", 1, '<meta name="robots" content="noindex,nofollow">')


def build_static_pages():
    build_saved_page()
    build_admin_page()
    guide = f'''<div class="prose"><div class="crumb" style="margin-top:24px"><a href="../">トップ</a> › 古民家の見方</div>
<h1 style="font-size:32px">古民家の見方 ― 改修する側から</h1>
<p>写真で惚れて、現地で迷う。古民家探しはだいたいそうなる。古い家を直して住んでいる側から、最初に見ておけばよかったと思うことを書いておく。</p>
<h2>「古民家」はどこからか</h2>
<p>決まった定義はない。目安としてよく使われるのは、建築基準法ができた1950年より前に、伝統的な木組みで建てられた家。このサイトもそれを軸にしている。ただ、それより少し新しくても、真壁や差鴨居の造りが残る家は載せている。逆に古くても、新建材で全面的に覆われた家は外している。</p>
<h2>柱の太さは、もう買えない</h2>
<p>欅の大黒柱が30cm角を超えていたら、それだけで家の格がわかる。差鴨居（さしがもい）は、柱と柱を太い横材でつないで壁なしで大空間をつくる仕組みで、間取りを大きく変えたい人には味方になる。逆に、壁で支えている家は、壁を抜くたびに補強がいる。</p>
<h2>2階が養蚕室だった家</h2>
<p>山梨の古民家には、2階や3階が蚕を飼う部屋だった家が多い。天井が低く窓が多い独特の空間で、そのまま寝室にするより、床を抜いて吹き抜けにする、アトリエにするなど、使い方を発想し直したほうが化ける。</p>
<h2>茅葺きにトタン</h2>
<p>茅の屋根を鉄板で覆った家は、雨は防げているが、中の茅の状態はわからない。トタンを残して塗り直すか、はがして茅を葺き直すか、瓦や鋼板に替えるか。かかる金額が一桁ずつ変わる。最初に方針を決めること。</p>
<h2>屋根から雨が入っている家は、時間との勝負</h2>
<p>床が抜けていても直せる。柱が傾いていても起こせる。ただ、屋根から入った雨は、柱の足元と梁の継ぎ目を毎年確実に腐らせる。雨漏りのある家を買うなら、最初の予算は屋根に全部回す。</p>
<h2>水回りは「新設」と思っておく</h2>
<p>古民家の台所・風呂・トイレは、後から増築された部分にあることが多い。そこが一番傷んでいる。浄化槽、下水の接続、汲み取りかどうか、井戸かどうか。ここが見積もりを大きく左右する。</p>
<h2>災害の区域は、敷地のどこにかかるか</h2>
<p>山あいの古民家は、土砂災害警戒区域（イエロー）や特別警戒区域（レッド）にかかっていることがある。レッドの中では建て替えや増築に制限がかかる。区域が敷地の端なのか建物の上なのかで意味がまるで違うので、各物件ページの「重ねるハザードマップ」で地図を開き、最後は窓口で確かめる。</p>
<h2>集落の中か、ぽつりと一軒か</h2>
<p>集落の中の家は、水路の掃除、道の草刈り、お祭り、組の付き合いが一緒についてくる。それを面倒と思うか、助け合える関係と思うかで、選ぶ家は変わる。ぽつりと一軒の家は自由だが、冬の雪かきも、何かあったときも自分で動くことになる。</p>
<h2>都市計画の「線引き」</h2>
<p>山梨の農村部の多くは「非線引区域」で、建て替えや用途の変更の自由度が比較的高い。一方、市街化調整区域や文化財の範囲にかかる家は、使い方に条件がつく。宿やお店にしたいなら、買う前に窓口と建築士に相談すること。</p>
<h2>最後に</h2>
<p>このサイトの「改修目線の見立て」は、公開資料に書かれた事実から読み取った見方で、現地を見たものではない。家の本当の状態は、内覧で、できれば建築士や大工と一緒に確かめてほしい。</p></div>'''
    page("guide/index.html", "古民家の見方 ― 改修する側から", guide, "古民家を買う・借りる前に、改修する側の目で見ておきたいこと。柱と差鴨居、養蚕の2階、茅葺きとトタン、雨漏り、水回り、災害区域、集落の付き合い。", 1)

    srcs = "".join(f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["name"])}</a>（確認日 {e(s["checked"])}）</li>' for s in SOURCES.values())
    about = f'''<div class="prose"><div class="crumb" style="margin-top:24px"><a href="../">トップ</a> › このサイトについて</div>
<h1 style="font-size:32px">このサイトについて</h1>
<h2>名前のこと</h2><p>{SITE_NAME}（こみんかちょう）。「帖」は、書きとめて綴じた帳面のこと。全国に散らばった古民家を、一冊の帳面のように集めて残していく、という意味でつけました。</p>
<p>{SITE_NAME}は、全国で買える・借りられる古民家を、古民家を改修して暮らしたい人、店や宿にしたい人のために見やすく並べ直したサイトです。山梨県から始め、順に全国へ広げています。</p>
<h2>物件の窓口は自治体</h2>
<p>物件の情報の元は、県や市町村が公開している空き家バンク等です。このサイトは自治体が運営・監修するものではありません。申込、内覧、価格の確認、契約は、すべて元の窓口と所有者のあいだで行われます。このサイトは物件の仲介をしませんし、問い合わせも受け付けていません。各物件ページの「問い合わせ先」から公式の窓口へどうぞ。</p>
<h2>何を載せているか</h2>
<p>おおむね1950年以前に建てられた木造の家、または築年は不詳でも古民家として紹介されている家を選んでいます。築年・面積・状態などは元の資料に書かれた事実をもとにし、文章はこのサイトで書き起こしています。「改修目線の見立て」は公開資料から読み取った見方で、現地調査ではありません。</p>
<h2>写真について</h2>
<p>物件の写真は、各物件の元の掲載（県・市町村の空き家バンク等）から引用し、写真の下に出典と元の掲載へのリンクを付けています。写真のない物件は、このサイトが描いたイメージの絵を載せています。トップの再生事例の写真は、中村建築設計工房・八ヶ岳の許可を得て掲載しています。掲載元の方で写真の掲載を望まれない場合は、運営会社までご連絡ください。すぐに取り下げます。</p>
<h2>情報の鮮度</h2>
<p>空き家バンクの物件は、契約が決まると掲載が終わります。このサイトは定期的に元の情報を確認して更新していますが、行き違いはあります。必ず元の窓口で最新の状況を確かめてください。</p>
<h2>出典</h2><ul>{srcs}{"".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(t)}</a></li>' for c in PREFS.values() for t, u in c.get("refs", []))}<li>地図：<a href="https://maps.gsi.go.jp/development/ichiran.html" target="_blank" rel="noopener">国土地理院 地理院タイル</a>、位置：国土地理院 住所検索</li></ul>
<h2>掲載の修正・削除</h2>
<p>物件の所有者の方、自治体のご担当の方で、掲載内容の修正や削除をご希望の場合は、運営会社までご連絡ください。</p>
<h2>運営</h2><p>未来エージェンシー株式会社<br>一級建築士事務所 有限会社ATA企画</p><p>古民家の改修に携わる建築士事務所と、地域の情報を届ける会社が一緒に運営しています。</p></div>'''
    page("about/index.html", "このサイトについて", about, f"{SITE_NAME}は全国の空き家バンク等の公開情報から古民家を選び、改修する人の目で整理したサイトです。", 1)
    rows = "".join(f'<tr><td>{e(pf)}</td><td>{e(n)}</td><td style="text-align:right">{k}件</td><td><a href="../{muni_path(pf, n)}">{SITE_URL}/{muni_path(pf, n)}</a></td></tr>'
                   for pf, c in PREFS.items() for n in c["munis"] if (k := sum(1 for p in props if p["pref"] == pf and p["muni"] == n)))
    banner = f'<a href="{SITE_URL}/" target="_blank" rel="noopener" style="display:inline-block;padding:10px 16px;border:1px solid #6b4f3a;border-radius:8px;background:#faf6ef;color:#3b2a1d;text-decoration:none;font-size:14px;line-height:1.5"><b style="font-size:17px">古民家帖</b><br>全国の空き家バンクから古民家だけを集めたサイト</a>'
    partners = f'''<div class="prose"><div class="crumb" style="margin-top:24px"><a href="../">トップ</a> › 空き家バンクご担当の方へ</div>
<h1 style="font-size:30px">空き家バンクご担当の方へ</h1>
<p>{SITE_NAME}は、県や市町村の空き家バンクに登録された物件のうち、古民家にあたる家を選んで紹介しているサイトです。古民家を探して改修したい人は、町の名前より先に「古民家」で探します。そういう人を、古民家のある町の空き家バンクへ送り届けるのがこのサイトの役目です。</p>
<h2>問い合わせは、すべて元の窓口へ</h2>
<p>{SITE_NAME}は仲介をしませんし、物件の問い合わせも受けません。物件ページには、空き家バンクの窓口の名前と電話番号、元の掲載ページへのボタンを載せています。見た人は、そのまま貴自治体の空き家バンクへ進みます。</p>
<h2>いま紹介している自治体</h2>
<p>自治体ごとのページがあります。貴自治体のページのアドレスは、下の表で探せます。</p>
<div style="overflow-x:auto"><table style="border-collapse:collapse;font-size:13px;width:100%"><thead><tr><th style="text-align:left">都道府県</th><th style="text-align:left">市町村</th><th>古民家</th><th style="text-align:left">ページ</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>リンクをいただけるとうれしいです</h2>
<p>空き家バンクのページや移住のページの「関連リンク」に、{SITE_NAME}を載せていただけると、古民家を探している人が貴自治体の物件にたどり着きやすくなります。トップでも、貴自治体のページでもかまいません。文字のリンクでも、下の小さな案内枠でも使えます。</p>
<p>文字のリンクの例</p>
<pre style="white-space:pre-wrap;font-size:12px;background:#f4efe6;padding:10px;border-radius:6px">&lt;a href="{SITE_URL}/"&gt;古民家帖（全国の空き家バンクの古民家）&lt;/a&gt;</pre>
<p>案内枠の見本</p>
<p>{banner}</p>
<pre style="white-space:pre-wrap;font-size:12px;background:#f4efe6;padding:10px;border-radius:6px">{e(banner)}</pre>
<h2>新しい古民家が登録されたら</h2>
<p>古民家にあたる物件が新しく空き家バンクに登録されたら、お知らせいただければ早めに載せます。掲載が終わった物件も、知らせていただければすぐ外します。</p>
<h2>写真と掲載内容について</h2>
<p>写真は元の掲載から引用し、出典とリンクを付けています。写真を外してほしい、内容を直してほしい、掲載をやめてほしい、というご希望には、すぐ対応します。</p>
<h2>連絡先</h2>
<p>未来エージェンシー株式会社（{SITE_NAME} 運営）<br>メール：info@mirai-agency.com</p></div>'''
    policy = f'''<div class="prose"><div class="crumb" style="margin-top:24px"><a href="../">トップ</a> › プライバシーと広告</div>
<h1 style="font-size:32px">プライバシーと広告について</h1>
<h2>運営者</h2><p>未来エージェンシー株式会社・一級建築士事務所 有限会社ATA企画。連絡先 info@mirai-agency.com</p>
<h2>アクセスの計測</h2><p>閲覧数を知るために Cloudflare Web Analytics を使っています。Cookie を使わず、個人を特定する情報は集めていません。</p>
<h2>いいね・保存の集計</h2><p>♡ いいね・しおり（保存）を押したり外したりすると、どの物件が何回押されたかを数えるために、物件の番号・押したか外したか・表示言語だけを送っています。IP アドレスや端末の情報は保存せず、だれが押したかはわかりません。いいね・保存した家の一覧そのものは、お使いの端末のブラウザにだけ記録されます。</p>
<h2>広告</h2><p>{SITE_NAME}は運営費をまかなうため、第三者配信の広告サービス（Google アドセンス）を使うことがあります。広告配信事業者は、Cookie を使って、このサイトや他のサイトへの過去のアクセスにもとづく広告を表示することがあります。パーソナライズ広告は <a href="https://adssettings.google.com/" target="_blank" rel="noopener">Google の広告設定</a> で無効にできます。詳しくは <a href="https://policies.google.com/technologies/ads?hl=ja" target="_blank" rel="noopener">Google の広告に関するポリシー</a> をご覧ください。広告には「広告」と表示し、物件の写真や間取り図より前には置きません。</p>
<h2>紹介リンク（アフィリエイト）</h2><p>物件ページの「この家を検討するときに」には、建物診断・リフォームの見積もり・引越し・保険・宿などの外部サービスへの紹介リンクを置くことがあります。「PR」と表示し、申し込みがあると{SITE_NAME}に紹介料が入ることがあります。紹介料の有無で物件の並び順や見立ての内容を変えることはありません。</p>
<h2>物件の情報</h2><p>物件の情報は、自治体の空き家バンク等が公開している資料から作っています。物件の問い合わせはこのサイトでは受け付けず、各物件ページの窓口へご案内しています。</p>
<h2>改定</h2><p>この内容は必要に応じて改めます。最終更新 {TODAY}</p></div>'''
    page("policy/index.html", "プライバシーと広告について", policy, f"{SITE_NAME}のアクセス計測、広告（Google アドセンス）、紹介リンク（PR）の扱いについて。", 1)
    page("partners/index.html", "空き家バンクご担当の方へ", partners, f"{SITE_NAME}は空き家バンクの古民家を紹介し、問い合わせはすべて元の窓口へ送っています。自治体ごとのページ、リンクのお願い、写真や掲載の修正の連絡先。", 1)
    page("404.html", "ページが見つかりません", '<h1 style="margin-top:40px">ページが見つかりません</h1><p>物件の掲載が終わった可能性があります。<a href="/">トップへ</a></p>', "", 0)


def build_redirect_only():
    """旧アドレス（kominka-yamanashi.pages.dev）のビルドでは、全ページを新アドレスへ301転送するだけにする"""
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    (OUT / "_redirects").write_text(f"/* {SITE_URL}/:splat 301\n", encoding="utf-8")
    (OUT / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={SITE_URL}/"><link rel="canonical" href="{SITE_URL}/"><a href="{SITE_URL}/">古民家帖は新しいアドレスに移りました</a>', encoding="utf-8")
    for f in [*(ROOT / "site").glob("google*.html"), *(ROOT / "site").glob("[0-9a-f]"*32 + ".txt")]:
        shutil.copy(f, OUT / f.name)
    print("redirect-only build ->", SITE_URL)


def main():
    import os
    if "kominka-yamanashi" in os.environ.get("CF_PAGES_URL", ""):
        return build_redirect_only()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "site" / "static", OUT / "static")
    for p in props:
        build_property(p)
    for pf, c in PREFS.items():
        for name in c["munis"]:
            build_muni(pf, name)
        build_pref(pf)
    build_index()
    ym = PREFS["山梨県"]["munis"]
    (OUT / "_redirects").write_text("".join(f"/m/{ym[n]['slug']}/ /{muni_path('山梨県', n)} 301\n" for n in ym), encoding="utf-8")
    build_static_pages()
    urls = [""] + ["guide/", "about/", "partners/", "policy/"] + [c["slug"] + "/" for c in PREFS.values()] + [muni_path(pf, n) for pf, c in PREFS.items() for n in c["munis"]] + [f"p/{p['id']}/" for p in props]
    pids = {p["id"] for p in props}
    urls += [u for k, (_, ids) in I18N_IDS.items() for u in [f"{k}/", f"{k}/services/", f"{k}/contact/"] + [f"{k}/p/{i}/" for i in sorted(ids) if i in pids]]
    urls += [f"{k}/prefecture/{PREF_SLUG[pf]}/" for k, (_, ids) in I18N_IDS.items() for pf in PREFS if any(p["pref"] == pf and p["id"] in ids for p in props)]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE_URL}/{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(("User-agent: *\nAllow: /\n" if PUBLIC else "User-agent: *\nDisallow: /\n") + f"Sitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    for f in [*(ROOT / "site").glob("google*.html"), *(ROOT / "site").glob("[0-9a-f]"*32 + ".txt")]:
        shutil.copy(f, OUT / f.name)
    import build_i18n
    nl = build_i18n.build_all()
    print(f"i18n {nl} langs")
    print(f"built {len(props)} properties, {sum(len(c['munis']) for c in PREFS.values())} munis, {len(PREFS)} prefs -> {OUT}")


if __name__ == "__main__":
    main()
