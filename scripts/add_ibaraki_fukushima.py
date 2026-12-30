"""茨城県・福島県の古民家を足す（12/30 の毎日2県）。
茨城：県の いばらき移住定住ポータル Re:BARAKI の「茨城県空き家バンク情報検索システム」iju-ibaraki.jp/residence/（ib_pref、各市町村の空き家バンク物件をまとめて載せる。
  詳細 /residence/akiya/NNNNN.html、写真は wp-content/uploads、680x420 の画像はほかの物件の案内なので使わない）。
福島：会津坂下町空き家バンク town.aizubange.fukushima.jp/site/akiya-bank/（fk_bange、写真は uploaded/image、間取りは物件ごとのPDF）。
値は data/raw/banks/*.json から手で写し、check() で確かめる。
  python3 scripts/add_ibaraki_fukushima.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw"
C = "2026-12-30"
Z = lambda s: unicodedata.normalize("NFKC", s)
HOT = dict(pref="茨城県", muni="常陸太田市", gun="", src="ib_pref", office="常陸太田市役所（空き家・空き地バンク じょうづるホーム）", tel="0294-72-3110", structure="木造")
BG = dict(pref="福島県", muni="会津坂下町", gun="河沼郡", src="fk_bange", office="会津坂下町役場 政策財務課 政策企画班（空き家バンク）", tel="0242-84-1504")
AB = "https://www.town.aizubange.fukushima.jp/uploaded/"

P = [
 dict(HOT, id="ibaraki-hitachiota-278", key="34282.html", place="中染町", no="空き家NO278", deal="売買", price=130, price_text="130万円",
      built="1941年（昭和16年）", year=1941, fa=129.74, la=310.91, rooms="8DK", floors="2階建て", util="電気、公営水道、プロパンガス、風呂・トイレあり", cond=3, cnote="補修が要る。費用は入居者負担（掲載による）",
      annex="駐車スペース、庭", access="水府支所まで0.6km、水府小学校・中学校まで1.1km、バス停まで100m（掲載による）", hazard="資料に記載なし。地図で確認", land_note="都市計画区域外。地図の位置は町の中心で、実際の所在地とは違う（掲載による）",
      setting="village", snote="常陸太田市中染町。旧水府村の山あい", feats=["昭和16年の2階建て", "8DKの部屋数", "130万円"],
      eye="昭和16年の2階建てで、8DKと部屋が多い。続き間の和室には長押や欄間が残る。130万円で、直しの費用は自分持ち。",
      must=["NO278", "1,300,000円", "129.74", "310.91", "1941"], imgs=([0, 1, 2, 3, 4, 5, 6], 7)),
 dict(HOT, id="ibaraki-hitachiota-257", key="30518.html", place="上河合町", no="空き家NO257", deal="売買", price=370, price_text="370万円",
      built="1948年（昭和23年）", year=1948, fa=104.13, la=429.47, rooms="6DK", floors="平屋", util="電気、公営水道、プロパンガス、風呂・トイレあり", cond=2, cnote="補修が要る。費用は入居者負担（掲載による）",
      annex="駐車スペース、庭", access="水郡線河合駅まで徒歩10分、幸久幼稚園まで0.7km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街化調整区域。地図の位置は町の中心で、実際の所在地とは違う（掲載による）",
      setting="village", snote="常陸太田市上河合町。駅まで歩ける田園", feats=["昭和23年の平屋", "6DK", "河合駅まで徒歩10分"],
      eye="昭和23年の瓦屋根の平屋。和室が縦に並び、台所と居間を合わせて6DK。庭も駐車場もあって、駅まで歩いて10分。",
      must=["NO257", "3,700,000円", "104.13", "429.47", "1948"], imgs=([0, 1, 2, 3, 4, 5, 6], 7)),
 dict(HOT, id="ibaraki-hitachiota-174", key="15749.html", place="東二町", no="空き家NO174", deal="賃貸", price=None, price_text="月4万5千円（賃貸）",
      built="1918年（大正7年）", year=1918, fa=113.53, la=639.26, rooms="4DK", floors="平屋", util="電気、公営水道、公共下水道、プロパンガス、風呂・トイレあり", cond=2, cnote="補修が要る。入居者の負担はなし（掲載による）",
      annex="駐車スペース、庭（敷地内の物置2棟は貸す対象外）", access="水郡線常陸太田駅まで徒歩17分、市役所まで0.8km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街化区域。地図の位置は町の中心で、実際の所在地とは違う（掲載による）",
      setting="town", snote="常陸太田市東二町。古い建物の残る商店会の一角", feats=["大正7年の平屋", "月4万5千円", "補修は入居者負担なし"],
      eye="大正7年の平屋を月4万5千円で借りられる。床の間の付いた続き間の和室に、板敷きと土間の台所。古い商店会の一角で、駅にも市役所にも歩いて行ける。",
      must=["NO174", "45,000円", "113.53", "639.26", "1918"], imgs=([0, 1, 2, 3, 4, 5, 6], 7)),
 dict(HOT, id="ibaraki-sakuragawa-50", key="32057.html", muni="桜川市", place="真壁町真壁", no="桜川市No.50", deal="売買", price=120, price_text="120万円",
      built="1925年（大正14年。別棟は昭和57年）", year=1925, fa=91.73, la=134.98, rooms="店舗、和室6畳2・8畳、台所（別棟に和室・洋室・風呂）", floors="2階建て", util="電気、公営水道、プロパンガス、風呂・トイレあり", cond=3, cnote="補修が要る。費用は入居者負担。旧耐震基準（掲載による）",
      annex="別棟（昭和57年、34.23㎡）。駐車は近隣", access="資料に記載なし", hazard="資料に記載なし。地図で確認", land_note="真壁の伝統的建造物群保存地区の中。建物の一部が伝統的建造物なので、買う前に市に確認を。保存地区の補助金や改修・創業の補助の対象（掲載による）",
      setting="town", snote="桜川市真壁町真壁。見世蔵の並ぶ伝統的建造物群保存地区", feats=["大正14年の店と住まい", "伝統的建造物群保存地区", "120万円"],
      office="桜川市役所（空き家バンク）", tel="0296-58-5111",
      eye="真壁の古い町並みに建つ大正14年の店舗付き住宅が120万円。建物の一部は伝統的建造物に特定されていて、直すときは保存地区の補助を使える。店を開くための補助も対象になる。",
      must=["No.50", "1,200,000円", "91.73", "134.98", "大正14年"], imgs=([0, 1, 2, 3, 4, 5], 6)),
 dict(HOT, id="ibaraki-kitaibaraki-118", key="30915.html", muni="北茨城市", place="華川町小豆畑", no="物件第118号", deal="売買", price=300, price_text="300万円",
      built="1949年（昭和24年）", year=1949, fa=95.21, la=426.07, rooms="和室6畳・6畳・7畳、キッチン、納戸", floors="平屋", util="風呂・トイレ・洗面所あり（設備の詳細は窓口で）", cond=2, cnote="補修が要る。費用は入居者負担。すぐ入居できる（掲載による）",
      annex="物置", access="華川小学校まで1.5km、常磐線磯原駅まで徒歩80分（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="北茨城市華川町小豆畑。山あいの集落", feats=["昭和24年の平屋", "和室3間と大きな納戸", "300万円"],
      office="北茨城市 都市計画課（空き家バンク）", tel="0293-43-1111",
      eye="昭和24年の平屋で、すぐに入居できる状態。和室が3つ並び、北側に大きな納戸がある。山あいの静かな集落で、周りは畑と林。",
      must=["第118号", "3,000,000円", "95.21", "426.07", "1949"], imgs=([0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14], 1)),
 dict(HOT, id="ibaraki-yachiyo-24", key="25119.html", muni="八千代町", gun="結城郡", place="塩本", no="No.24", deal="売買", price=380, price_text="380万円",
      built="1945年（昭和20年）", year=1945, fa=42.14, la=273.82, rooms="3DK", floors="平屋", util="電気、井戸水、プロパンガス、風呂・トイレあり", cond=2, cnote="補修が要る。費用は相談（掲載による）。旧耐震基準",
      annex="駐車スペース、庭", access="資料に記載なし", hazard="資料に記載なし。地図で確認", land_note="市街化調整区域（掲載による）",
      setting="village", snote="八千代町塩本。日当たりのいい静かな農村", feats=["昭和20年の平屋", "縁側つき3DK", "380万円"],
      office="八千代町役場（空き家バンク）", tel="0296-49-3945",
      eye="昭和20年の小さな平屋で、和室2間の前に縁側がつく。42㎡と小ぶりなので、一人暮らしや週末の家に手ごろ。水は井戸。",
      must=["No.24", "3,800,000円", "42.14", "273.82", "1945"], imgs=([1], 2)),
 dict(BG, id="fukushima-aizubange-47", key="14824.html", place="青木", no="物件番号47", deal="売買", price=350, price_text="350万円",
      built="1912年（1974年に増築）", year=1912, fa=95.86, la=415.67, rooms="和室中心（一部2階）", structure="木造草葺平屋建て、一部2階", floors="平屋（一部2階）",
      util="電気、上水道、プロパンガス、簡易（汲み取り）トイレ、光回線の利用可", cond=3, cnote="水回りとボイラーの修繕が要る（掲載による）",
      annex="付属建物（小屋）、駐車スペース", access="スクールバスで小学校へ（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="会津坂下町青木。喜多方への道に近い集落", feats=["1912年の草葺きの家", "小屋つき", "350万円"],
      eye="1912年に建った草葺きの家で、1974年に増築している。外から見ると草葺きは隠れているが、骨組みは明治の終わりのもの。小屋がついて350万円。",
      must=["物件番号47", "350万円", "95.86", "415.67", "1912年"], imgs=([4, 5, 6, 7, 8, 9, 10, 11, 12, 13], None), plan_pdf=AB + "attachment/8073.pdf"),
 dict(BG, id="fukushima-aizubange-88", key="19636.html", place="束松", no="物件番号88", deal="売買", price=150, price_text="150万円",
      built="1949年（昭和24年）", year=1949, fa=168.29, la=526.47, rooms="5DK", structure="木造2階建て", floors="2階建て",
      util="電気、ガス、上水道、洋式トイレ（合併浄化槽）", cond=1, cnote="リフォーム済みで水回りの修繕はいらない（掲載による）",
      annex="車庫、物置、蔵、畑、駐車5台以上", access="会津坂下ICまで車で5分、洲走の湯まで車で5分（掲載による）", hazard="資料に記載なし。地図で確認", land_note="定期的に管理されている（掲載による）",
      setting="woods", snote="会津坂下町束松。山あいの一軒家", feats=["昭和24年の2階建て", "蔵と畑つき", "水回りは直してある"],
      eye="昭和24年の2階建てで、水回りはもう直してある。蔵と車庫と畑がつき、山あいの静かな場所。150万円で、家具を入れればすぐ暮らせる。",
      must=["物件番号88", "150万円", "168.29", "526.47", "昭和24年"], imgs=([4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19], None), plan_pdf=AB + "attachment/10995.pdf"),
 dict(BG, id="fukushima-aizubange-51", key="15004.html", place="御池田", no="物件番号51", deal="売買", price=400, price_text="400万円",
      built="1950年（昭和25年）", year=1950, fa=95.04, la=476.75, rooms="7K", structure="木造木羽葺平家建て", floors="平屋",
      util="電気、井戸水、プロパンガス、簡易水洗トイレ", cond=2, cnote="外壁の一部と給湯器の修繕が要る。家財の処分は売主がする（掲載による）",
      annex="付属建物、駐車スペース", access="町道阿賀川線に近い（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="会津坂下町御池田。喜多方・会津若松へ出やすい", feats=["昭和25年の平屋", "7Kの部屋数", "付属建物つき"],
      eye="昭和25年の平屋で、木羽葺きの屋根。7Kと部屋が多く、階段がない。付属建物があるので、店や仕事場にも使える。",
      must=["物件番号51", "400万円", "95.04", "476.75", "1950年"], imgs=([4, 5, 6, 7, 8, 9, 10, 11], None), plan_pdf=AB + "attachment/8179.pdf"),
]

CREDIT = {"ib_pref": "茨城県空き家バンク情報検索システム（いばらき移住定住ポータル Re:BARAKI）", "fk_bange": "会津坂下町空き家バンク"}


def bank(b):
    return json.loads((RAW / "banks" / f"{b}.json").read_text(encoding="utf-8"))["details"]


def pre(bank, pkey):
    out = {}
    for ln in (RAW / "preview" / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey and len(a) >= 5:
            out.setdefault(int(a[1]), a[-1])
    return out


def check(q, text):
    bz = Z(re.sub(r"\s+", "", text))
    for m in q["must"]:
        assert Z(m).replace(" ", "") in bz, (q["id"], m)
    assert not re.search("交渉中|商談中|成約済|契約済", bz.split("新着物件")[0]), q["id"]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = next(x for x in bank(q["src"]) if x["url"].endswith("/" + q["key"]))
        url = r["url"]
        check(q, r["body"])
        pv = pre(q["src"], q["key"].replace(".", "_"))
        ph, pl = q["imgs"]
        imgs = [{"url": pv[i], "caption": ""} for i in ph]
        if pl is not None:
            imgs.append({"url": pv[pl], "caption": "間取り図（元の掲載）", "plan": True})
        ps = {"images": imgs}
        if q.get("plan_pdf"):
            ps["plan_pages"] = [q["plan_pdf"]]
            ps["plan_page_nums"] = [0]
        assert all("680x420" not in i["url"] for i in imgs), q["id"]
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": url, "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": q.get("floors", ""), "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = dict(ps, credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=url, geo_q=geo)
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ibaraki/fukushima", len(P))


if __name__ == "__main__":
    main()
