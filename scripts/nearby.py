"""物件のまわりの施設（スーパー・コンビニ・病院など）を、距離つきの一覧と地図の印にする。

data/osm_poi.json（OpenStreetMap から取り出した {k,name,lat,lng}）を読む。
ほかのサイト（北杜市サンプルなど）でも、CATS と render() をそのまま使える。
"""
from __future__ import annotations
import json, math, urllib.parse
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# キー: (見出し, 色, 何km以内, 何件まで)
CATS = {
    "super": ("スーパー", "#2f7d4f", 15, 3),
    "conv": ("コンビニ", "#2b6cb0", 10, 3),
    "med": ("病院・診療所", "#c0392b", 15, 3),
    "drug": ("ドラッグストア", "#8e44ad", 15, 2),
    "post": ("郵便局", "#d35400", 10, 1),
    "school": ("小学校・中学校", "#7f6a00", 10, 2),
    "station": ("駅", "#34495e", 20, 2),
    "diy": ("ホームセンター", "#a0522d", 25, 2),
    "bath": ("温泉・銭湯", "#16857a", 15, 2),
}

_POIS = None


def pois():
    global _POIS
    if _POIS is None:
        f = ROOT / "data" / "osm_poi.json"
        _POIS = json.loads(f.read_text(encoding="utf-8"))["pois"] if f.exists() else []
    return _POIS


def has_ksj():
    return any(p.get("src") == "ksj" for p in pois())


def dist_m(a, b, c, d):
    r = 6371000
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = p2 - p1, math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def dist_txt(m):
    if m < 1000:
        return f"約{int(round(m, -1))}m"
    return f"約{m / 1000:.1f}km"


def find(lat, lng):
    """カテゴリごとに近い順で返す。{k: [{name,lat,lng,m}]}"""
    out = {}
    for k, (_, _, km, n) in CATS.items():
        cand = []
        seen = set()
        for p in pois():
            if p["k"] != k:
                continue
            nm = p["name"]
            if nm.startswith("旧") or "閉店" in nm or "跡" in nm[-2:]:
                continue
            if k == "med" and ("歯科" in nm or "デンタル" in nm or "医務室" in nm or "ホーム" in nm or "矯正" in nm):
                continue
            m = dist_m(lat, lng, p["lat"], p["lng"])
            if m > km * 1000:
                continue
            c = {**p, "m": m}
            if k == "station" and not nm.endswith("駅"):
                c["name"] = nm + "駅"
            cand.append(c)
        cand.sort(key=lambda x: x["m"])
        picked = []
        for c in cand:
            key = (c["name"], round(c["lat"], 3), round(c["lng"], 3))
            if key in seen:
                continue
            seen.add(key)
            picked.append(c)
            if len(picked) >= n:
                break
        if picked:
            out[k] = picked
    return out


def gmap(name, lat, lng):
    return f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(name)}%20{lat},{lng}"


def render(lat, lng):
    """(一覧のHTML, 地図に置く印のJSON) を返す。何もなければ ("", "[]")"""
    found = find(lat, lng)
    if not found:
        return "", "[]"
    marks = []
    blocks = []
    i = 0
    for k, items in found.items():
        label, color, km, _ = CATS[k]
        lis = []
        for it in items:
            i += 1
            marks.append({"i": i, "k": k, "c": color, "n": it["name"], "la": it["lat"], "lo": it["lng"], "d": dist_txt(it["m"])})
            lis.append(f'<li data-i="{i}"><span class="no" style="background:{color}">{i}</span><span class="nm">{e(it["name"])}</span>'
                       f'<span class="ds">{dist_txt(it["m"])}</span><a href="{gmap(it["name"], it["lat"], it["lng"])}" target="_blank" rel="noopener">地図</a></li>')
        blocks.append(f'<div class="nb-cat"><h3><i style="background:{color}"></i>{label}<small>{km}km以内・近い順</small></h3><ul>{"".join(lis)}</ul></div>')
    missing = [CATS[k][0] for k in CATS if k not in found]
    note = (f'<p class="nb-note">{"・".join(missing)}は、地図データで近くに見つからなかったか、まだ取り込めていません。下のボタンでGoogleマップから探せます。</p>'
            if missing else "")
    html = f'<div class="nb">{"".join(blocks)}</div>{note}'
    return html, json.dumps(marks, ensure_ascii=False)


CSS = """
.nb{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:6px 18px;margin:12px 0 0}
.nb-cat h3{font-size:14px;margin:10px 0 4px;display:flex;align-items:center;gap:6px}
.nb-cat h3 i{width:10px;height:10px;border-radius:50%;display:inline-block}
.nb-cat h3 small{font-weight:400;color:var(--ink2);font-size:11px;margin-left:auto}
.nb-cat ul{list-style:none;margin:0;padding:0}
.nb-cat li{display:flex;align-items:center;gap:8px;padding:7px 0;border-bottom:1px solid var(--line);font-size:14px;cursor:pointer}
.nb-cat li .no{flex:0 0 20px;height:20px;border-radius:50%;color:#fff;font-size:11px;line-height:20px;text-align:center}
.nb-cat li .nm{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.nb-cat li .ds{font-variant-numeric:tabular-nums;font-weight:600;white-space:nowrap}
.nb-cat li a{font-size:12px;color:var(--ink2);white-space:nowrap}
.nb-note{font-size:12px;color:var(--ink2);margin:8px 0 0}
.nbm{width:22px;height:22px;border-radius:50%;color:#fff;font:600 11px/22px sans-serif;text-align:center;border:2px solid #fff;box-shadow:0 1px 3px rgba(0,0,0,.4)}
"""

JS = """
(function(m,M){var ly={};var b=[];M.forEach(function(x){var ic=L.divIcon({className:'',html:'<div class="nbm" style="background:'+x.c+'">'+x.i+'</div>',iconSize:[22,22],iconAnchor:[11,11]});
var mk=L.marker([x.la,x.lo],{icon:ic}).addTo(m).bindPopup('<b>'+x.n.replace(/</g,'&lt;')+'</b><br>'+x.d);ly[x.i]=mk;b.push([x.la,x.lo]);});
if(b.length){b.push(m.getCenter());m.fitBounds(b,{padding:[24,24],maxZoom:15});}
[].forEach.call(document.querySelectorAll('.nb-cat li'),function(li){li.addEventListener('click',function(ev){if(ev.target.tagName==='A')return;var mk=ly[li.dataset.i];if(!mk)return;
document.getElementById('mini').scrollIntoView({behavior:'smooth',block:'center'});m.setView(mk.getLatLng(),15);mk.openPopup();});});
})"""
