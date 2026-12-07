"""data/properties.json で lat が空の物件に、国土地理院の住所検索で位置（大字の中心）を入れる。GitHub Actions で実行。

物件ごとの "geo_q"（例：長野県長野市中条御山里）を検索する。番地までは入れない（物件の場所を出さないため）。
"""
import json, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "data" / "properties.json"


def main():
    props = json.loads(F.read_text(encoding="utf-8"))
    n = 0
    for p in props:
        if p.get("lat") or not p.get("geo_q"):
            continue
        url = "https://msearch.gsi.go.jp/address-search/AddressSearch?q=" + urllib.parse.quote(p["geo_q"])
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kominkacho-site-builder/1.0"}), timeout=30) as r:
                res = json.loads(r.read())
        except Exception as ex:
            print("fail", p["id"], ex)
            continue
        if not res:
            print("none", p["id"], p["geo_q"])
            continue
        best = next((x for x in res if x["properties"]["title"] == p["geo_q"]), res[0])
        lng, lat = best["geometry"]["coordinates"]
        p["lat"], p["lng"] = round(lat, 6), round(lng, 6)
        print(p["id"], p["geo_q"], "->", best["properties"]["title"], lat, lng)
        n += 1
        time.sleep(1)
    F.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("geocoded", n)


if __name__ == "__main__":
    main()
