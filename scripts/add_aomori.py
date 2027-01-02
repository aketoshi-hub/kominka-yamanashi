"""青森県の古民家を足す（1/2 の毎日2県。沖縄は公開中の物件に古民家が見当たらず該当なし）。
五所川原圏域空き家バンク（五所川原市・つがる市・鰺ヶ沢町・深浦町・鶴田町・中泊町の共同、ao_gosho。
  一覧 ijuu/akiya/{gosho,tsugaru,...}akiya.html に「交渉状況」欄、物件詳細PDF files/NNN.pdf、2ページ目が間取り図と地図）。
  python3 scripts/add_aomori.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw"
C = "2027-01-02"
Z = lambda s: unicodedata.normalize("NFKC", s)
F = "https://www.city.goshogawara.lg.jp/ijuu/akiya/files/"

P = [
 dict(id="aomori-goshogawara-240", muni="五所川原市", place="高瀬", pdf=F + "240.pdf", list_url="https://www.city.goshogawara.lg.jp/ijuu/akiya/goshoakiya.html",
      office="アセットクルー株式会社（五所川原圏域空き家バンクの物件担当事業者）", tel="0172-88-7761", no="登録NO.240", price=180, price_text="180万円",
      built="1930年（昭和5年）", year=1930, fa=189.25, la=1315.27, rooms="和室中心の平屋（屋根裏部屋あり）", structure="木造", floors="平屋",
      util="電気、公営水道、プロパンガス、灯油の風呂、水洗トイレ（合併処理浄化槽）", cond=2, cnote="多少の補修が要る。費用は入居者負担。残置物は売主が撤去する（掲載による）",
      annex="倉庫（1階23.14㎡・2階9.91㎡）、車庫、物置、庭、隣の畑（農地法の許可が要る）", access="バス停まで0.3km、駅まで4.5km、小学校まで3.0km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="敷地は約398坪（掲載による）",
      setting="village", snote="五所川原市高瀬。岩木川沿いの田園の集落", feats=["昭和5年の平屋", "敷地398坪", "180万円"],
      eye="昭和5年の平屋で、延床189㎡と大きい。屋根裏部屋と2階建ての倉庫がつき、敷地は398坪。手を入れるところは少しで、180万円。",
      must=["240", "180万円", "189.25", "1,315.27", "昭和5年", "高瀬"], clip=[0.08, 0.07, 0.98, 0.47]),
 dict(id="aomori-tsugaru-262", muni="つがる市", place="豊富町千貫", pdf=F + "262.pdf", list_url="https://www.city.goshogawara.lg.jp/ijuu/akiya/tsugaruakiya.html",
      office="株式会社東奥宅建（五所川原圏域空き家バンクの物件担当事業者）", tel="0173-34-8711", no="登録NO.262", price=150, price_text="150万円",
      built="明治12年（昭和56年に増築）", year=1879, fa=246.77, la=3038.16, rooms="和室中心の平屋", structure="木造", floors="平屋",
      util="電気、井戸水、プロパンガス、灯油の風呂、汲み取りトイレ", cond=3, cnote="大幅な補修が要る。費用は入居者負担。現況有姿で、売主は契約不適合責任を負わない（掲載による）",
      annex="倉庫（1階24.30㎡・2階8.10㎡）、車庫、物置、庭、畑987㎡（農業委員会の許可が要る）", access="バス停まで0.5km、市役所まで1.0km、駅まで9.0km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="昭和62年頃から空き家。ここ10年は換気程度の管理（掲載による）",
      setting="village", snote="つがる市豊富町。岩木山を望む津軽平野の集落", feats=["明治12年の平屋", "敷地919坪と畑", "150万円"],
      eye="明治12年に建った平屋で、延床は247㎡ある。敷地は畑を含めて919坪。長く空き家で、大きく直す前提の150万円。",
      must=["262", "150万円", "246.77", "3,038.16", "明治12年", "豊富町千貫"], clip=[0.08, 0.06, 0.98, 0.49]),
]


def main():
    d = json.loads((RAW / "banks" / "ao_gosho.json").read_text(encoding="utf-8"))
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = next(x for x in d["details"] if x["url"] == q["pdf"])
        bz = Z(re.sub(r"\s+", "", r["body"]))
        for m in q["must"]:
            assert Z(m).replace(" ", "") in bz, (q["id"], m)
        lb = Z(re.sub(r"\s+", "", next(x for x in d["list"] if x["url"] == q["list_url"])["body"]))
        n = q["no"].split(".")[-1]
        seg = lb.split("登録No." + n)[1].split("登録No.")[0]
        assert "交渉状況" in seg and not re.search("交渉中|商談中|成約", seg), (q["id"], seg[-40:])
        geo = "青森県" + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": "青森県", "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": "ao_gosho", "src_no": q["no"],
             "url": q["list_url"], "pdf": q["pdf"], "office": q["office"], "tel": q["tel"], "deal": "売買", "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": q["floors"], "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = {"pdf": q["pdf"], "pdf_min": [240, 160], "plan_pages": [q["pdf"]], "plan_page_nums": [1], "plan_clip": q["clip"],
                                 "credit": "写真：五所川原圏域空き家バンクの掲載", "credit_url": q["pdf"], "geo_q": geo}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("aomori", len(P))


if __name__ == "__main__":
    main()
