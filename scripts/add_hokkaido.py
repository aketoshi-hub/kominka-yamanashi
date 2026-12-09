"""北海道の古民家（北海道空き家情報バンク、道の運営）を properties.json と photo_sources.json に足す。
data/raw/seeds/hokkaido.json（collect_seeds）の物件ページの文字を写し、見立ては手で書いた。
北海道は開拓の歴史が新しく、594件のうち戦前の家は2件だけ（2026-12-10時点）。
  python3 scripts/add_hokkaido.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = json.loads((ROOT / "data" / "raw" / "seeds" / "hokkaido.json").read_text(encoding="utf-8"))
PREF = "北海道"
C = "2026-12-10"
B = "https://www.hokkaido-akiya.com/detail?id="

P = [
 {"id": "hokkaido-mashike-110", "rid": "110", "muni": "増毛町", "place": "稲葉町", "geo_q": "北海道増毛郡増毛町稲葉町2丁目",
  "src_no": "登録番号00110", "office": "増毛町 企画財政課企画係", "tel": "0164-53-1110", "deal": "賃貸", "price": None,
  "price_text": "賃貸 月58,000円", "built": "1934年", "year": 1934, "structure": "木造", "floors": "2階建て",
  "floor_area": 95.85, "land_area": None, "rooms": "", "annex": "", "cond": 0, "cond_note": "登録に傷みの記載なし",
  "utilities": "トイレは汲み取り（洋式）。ほかは資料で確認", "setting": "town", "setting_note": "ニシン漁で栄えた港町、増毛の町なか",
  "features": ["昭和9年の木造2階建て", "延床95.85㎡", "借りて住める（月58,000円）"],
  "eye": "昭和9年の木造2階建て。北海道の空き家バンク594件のうち、戦前に建った家はこれを含めて2件しかない。増毛はニシン漁で栄えた港町で、明治や大正の商家が今も町に残る。賃貸なので、手を入れるなら範囲と費用の分担を持ち主と先に決めること。トイレは汲み取り。",
  "ease": 2, "ease_note": "賃貸。改修は持ち主との相談次第",
  "plans": ["https://www.hokkaido-akiya.com/data/documents/161009603756e7accbd1da3.jpg", "https://www.hokkaido-akiya.com/data/documents/6992879756e7accbd1e30.jpg"]},
 {"id": "hokkaido-otofuke-3059", "rid": "3059", "muni": "音更町", "place": "木野西通", "geo_q": "北海道河東郡音更町木野西通9丁目",
  "src_no": "登録番号03059", "office": "株式会社土屋ホーム不動産（北海道空き家情報バンクの問合せ窓口）", "tel": "0155-36-3323", "deal": "売買",
  "price": 60, "price_text": "60万円", "built": "1945年", "year": 1945, "structure": "木造", "floors": "2階建て",
  "floor_area": 95.58, "land_area": 132.78, "rooms": "", "annex": "", "cond": 0, "cond_note": "登録に傷みの記載なし。引き渡し時期は相談",
  "utilities": "上水道・下水道", "setting": "town", "setting_note": "帯広の北どなり、音更町木野の住宅地",
  "features": ["昭和20年の木造2階建て", "上水道・下水道あり", "60万円"],
  "eye": "昭和20年、終戦の年に建った木造2階建てが60万円。帯広の市街から近い住宅地で、上下水道も来ている。古民家らしい太い梁が残るかは写真だけでは分からないので、内覧で天井裏をのぞいてほしい。寒冷地の古い家は断熱がほぼないと考え、窓と壁の断熱を改修の柱に置くこと。",
  "ease": 3, "ease_note": "断熱の改修が前提"},
]


def main():
    rec = {B + p["rid"]: RAW[B + p["rid"]][0] for p in P}
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("hokkaido-")}
    for q in P:
        r = rec[B + q["rid"]]
        body = r["body"]
        assert q["built"][:4] in body and str(q["src_no"][-5:]) in body, q["id"]
        p = {k: v for k, v in q.items() if k not in ("rid", "plans")}
        p.update({"pref": PREF, "src": "hokkaido", "url": B + q["rid"], "roof": "", "hazard": "資料で確認", "access": "",
                  "beams": "", "land_note": "", "law": "", "checked": C})
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        ims = [u for u in r["imgs"] if "/data/photos/" in u][:1]  # 2枚目以降は元の掲載でも153×102の小さな画像
        phs["props"][p["id"]] = {"images": [{"url": u, "caption": ""} for u in ims] + [{"url": u, "caption": f"間取り図{i}", "plan": True} for i, u in enumerate(q.get("plans", []), 1)],
                                 "credit": "写真：北海道空き家情報バンク（北海道）の物件情報", "credit_url": p["url"], "geo_q": p["geo_q"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("hokkaido", len(P))


if __name__ == "__main__":
    main()
