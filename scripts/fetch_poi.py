"""周辺施設（data/osm_poi.json）を集め直す。GitHub Actions で手動実行する。

1) OpenStreetMap（Overpass）から、物件のある都道府県のスーパー・コンビニ・病院・郵便局・学校・駅・ドラッグストア・ホームセンター・温泉。
2) 病院が取れなかったときは、国土数値情報「医療機関」（P04）で補う。
取れなかった種類は、前のファイルの中身を残す。
"""
from __future__ import annotations
import io, json, re, time, urllib.parse, urllib.request, zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "osm_poi.json"
UA = {"User-Agent": "kominkacho-site-builder/1.0"}
EPS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
       "https://overpass.kumi.systems/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
PREF_CODE = {"山梨県": "19", "長野県": "20", "京都府": "26", "東京都": "13", "静岡県": "22", "埼玉県": "11", "愛知県": "23", "神奈川県": "14"}


def kind(t):
    a, s = t.get("amenity"), t.get("shop")
    if s == "supermarket": return "super"
    if s == "convenience": return "conv"
    if s == "chemist": return "drug"
    if s in ("doityourself", "hardware"): return "diy"
    if a in ("hospital", "clinic", "doctors"): return "med"
    if a == "post_office": return "post"
    if a == "public_bath" or t.get("leisure") == "spa": return "bath"
    if t.get("railway") == "station": return "station"
    if a == "school":
        n = t.get("name", "")
        if re.search(r"小学校|中学校|義務教育学校", n) and not re.search(r"高等|大学|専門", n):
            return "school"
    return None


def http(url, data=None, timeout=200):
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def overpass(pref):
    q = f"""[out:json][timeout:180];area["name"="{pref}"]["admin_level"="4"]->.a;(
nwr["shop"~"^(supermarket|convenience|chemist|doityourself|hardware)$"](area.a);
nwr["amenity"~"^(hospital|clinic|doctors|post_office|school|public_bath)$"](area.a);
nwr["leisure"="spa"](area.a);
nwr["railway"="station"]["name"](area.a);
);out center tags;"""
    body = urllib.parse.urlencode({"data": q}).encode()
    for attempt in range(5):
        for ep in EPS:
            try:
                j = json.loads(http(ep, body))
            except Exception as ex:
                print("overpass fail", ep, ex)
                continue
            out = []
            for e in j.get("elements", []):
                t = e.get("tags", {})
                k = kind(t)
                nm = (t.get("name") or t.get("name:ja") or t.get("brand") or "").split(";")[0].strip()
                la = e.get("lat") or (e.get("center") or {}).get("lat")
                lo = e.get("lon") or (e.get("center") or {}).get("lon")
                if k and nm and la:
                    out.append({"k": k, "name": nm, "lat": round(la, 6), "lng": round(lo, 6), "osm": f'{e["type"][0]}{e["id"]}'})
            print(pref, ep, len(out))
            return out
        time.sleep(60 * (attempt + 1))
    return None


def ksj_med(code):
    url = f"https://nlftp.mlit.go.jp/ksj/gml/data/P04/P04-20/P04-20_{code}_GML.zip"
    try:
        z = zipfile.ZipFile(io.BytesIO(http(url)))
    except Exception as ex:
        print("ksj fail", ex)
        return []
    names = z.namelist()
    print("ksj files", names[:20])
    out = []
    gj = [n for n in names if n.lower().endswith(".geojson")]
    if gj:
        d = json.loads(z.read(gj[0]).decode("utf-8", "replace"))
        for f in d["features"]:
            p, c = f["properties"], f["geometry"]["coordinates"]
            if str(p.get("P04_001")) in ("1", "2") and p.get("P04_002"):
                out.append({"k": "med", "name": p["P04_002"], "lat": round(c[1], 6), "lng": round(c[0], 6), "src": "ksj"})
        return out
    xml = [n for n in names if n.lower().endswith(".xml") and "META" not in n.upper()]
    if not xml:
        return out
    s = z.read(xml[0]).decode("utf-8", "replace")
    pts = {i: (float(a), float(b)) for i, a, b in re.findall(r'<gml:Point gml:id="([^"]+)">\s*<gml:pos>([\d.]+) ([\d.]+)', s)}
    for blk in re.findall(r"<ksj:MedicalInstitution.*?</ksj:MedicalInstitution>", s, re.S):
        ref = re.search(r'xlink:href="#([^"]+)"', blk)
        typ = re.search(r"<ksj:medicalInstitutionType[^>]*>(\d)", blk)
        nm = re.search(r"<ksj:name>([^<]+)", blk)
        if ref and nm and typ and typ.group(1) in ("1", "2") and ref.group(1) in pts:
            la, lo = pts[ref.group(1)]
            out.append({"k": "med", "name": nm.group(1), "lat": round(la, 6), "lng": round(lo, 6), "src": "ksj"})
    return out


def main():
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"pois": []}
    props = json.loads((ROOT / "data" / "properties.json").read_text(encoding="utf-8"))
    prefs = sorted({p.get("pref", "山梨県") for p in props})
    new, got = [], set()
    for pf in prefs:
        r = overpass(pf) or []
        new += r
        got |= {x["k"] for x in r}
        if pf in PREF_CODE:
            # OSMの病院は登録が少ないので、国土数値情報で補う（近くに同じものがあれば足さない）
            osm_med = [x for x in r if x["k"] == "med"]
            m = [x for x in ksj_med(PREF_CODE[pf])
                 if not any(abs(x["lat"] - o["lat"]) < 0.0008 and abs(x["lng"] - o["lng"]) < 0.001 for o in osm_med)]
            print(pf, "ksj med added", len(m))
            new += m
            if m:
                got.add("med")
        time.sleep(10)
    pois = [x for x in old["pois"] if x["k"] not in got] + new
    src = "© OpenStreetMap contributors (ODbL)" + ("／国土数値情報（医療機関）国土交通省" if any(x.get("src") == "ksj" for x in pois) else "")
    OUT.write_text(json.dumps({"source": src, "fetched": time.strftime("%Y-%m-%d"), "pois": pois}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(Counter(x["k"] for x in pois))


if __name__ == "__main__":
    main()
