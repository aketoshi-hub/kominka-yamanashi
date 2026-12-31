"""山形県・秋田県の古民家を足す（12/31 の毎日2県）。
山形：もがみ空き家の杜（最上地域空き家活用促進協議会）mogami.akiyanomori.jp（ym_mogami、写真は wp-content/uploads の -1440x1080、02 が間取り、03 は物置の間取りで外す）。
  遊佐町IJUターンポータル yuza-iju.com（ym_yuza、町の空き家バンク。写真は -300x300 を外すと大きい版、外観→位置図→間取図の順。位置図は外す）。
秋田：大仙市空き家バンク（ak_daisen、一覧 archive/p20260630102350 と物件PDF、PDF1ページ目に外観と間取り）。
  能代市空き家バンク（ak_noshiro、一覧 akiya-bank/11098 と物件PDF1枚に外観・間取り・写真）。
値は data/raw/banks/*.json と data/raw/links/akpdf.txt から手で写し、check() で確かめる。
  python3 scripts/add_yamagata_akita.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw"
C = "2026-12-31"
Z = lambda s: unicodedata.normalize("NFKC", s)
MG = "https://mogami.akiyanomori.jp/wp/wp-content/uploads/2026/08/shinjo-numata-147-"
YZ = "https://www.yuza-iju.com/wp-content/uploads/"
YUZA = dict(pref="山形県", muni="遊佐町", gun="飽海郡", src="ym_yuza", office="遊佐町 空き家移住支援員（遊佐町空き家バンク）", tel="0234-72-3981")

P = [
 dict(pref="山形県", muni="新庄市", gun="", src="ym_mogami", key="shinjo-25007", place="沼田町", no="シ25007", deal="売買", price=600, price_text="600万円",
      office="一般社団法人温故知新（もがみ空き家の杜）", tel="",
      built="1870年（明治3年）", year=1870, fa=95.86, la=661.19, rooms="居間、台所、和室4、風呂、トイレ2", structure="木造", floors="平屋",
      util="電気、ガス、水道、下水道、水洗トイレ", cond=3, cnote="大幅な補修が要る（掲載による）",
      annex="物置、庭", access="横町停留所まで約180m、新庄駅まで約1.1km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街地の中（掲載による）",
      setting="town", snote="新庄市沼田町。駅と市役所に歩いて行ける市街地", feats=["明治3年の平屋", "和室の続く間取り", "庭と物置つき"],
      eye="明治3年に建った平屋が、新庄の市街地に残っている。和室が続く間取りで、庭が広い。駅まで歩いて15分。大きく直す前提で600万円。",
      must=["シ25007", "600万円", "95.86", "661.19", "明治3年", "沼田町"],
      images=[MG + "01-1440x1080.jpg"] + [MG + f"{n:02d}-1440x1080.jpg" for n in (4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 19, 21, 23, 25)],
      plan=MG + "02-1440x1440.jpeg"),
 dict(YUZA, id="yamagata-yuza-205", key="no-205-fukura", place="吹浦", no="No.205", deal="売買", price=260, price_text="260万円",
      built="1933年（昭和8年。昭和51年に増築）", year=1933, fa=154.78, la=774.79, rooms="1階 和室8畳2・6畳4、台所、風呂、トイレ、洗面所／2階 和室8畳", structure="木造瓦葺平屋建て（北側の増築部分は2階建て）", floors="平屋（増築部分は2階）",
      util="電気、公共水道、公共下水道、プロパンガス、水洗トイレ", cond=2, cnote="古民家部分とリフォームした増築部分がある（掲載による）",
      annex="小屋、車庫、駐車4台、隣の畑184㎡（畑の移転は農業委員会の許可が要る）", access="スーパーまで約400m、遊佐小学校まで約6.7km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="遊佐町吹浦。鳥海山のふもと、日本海に近い集落", feats=["昭和8年の古民家部分", "和室7間", "畑つき260万円"],
      eye="昭和8年の古民家部分に、昭和51年の増築がつながった家。和室が7つあり、敷地は774㎡と広い。隣の畑も一緒で260万円。",
      must=["205", "260万円", "154.78", "774.79", "昭和8年", "吹浦"],
      images=[YZ + "2025/10/" + f for f in ("gaikann.jpg", "gennkan.jpg", "1f-washitu.jpg", "1f-washitu2.jpg", "2f.jpg", "kitchen_792.jpg", "datui.jpg", "bath.jpg", "toilet.jpg", "syako.jpg")],
      plan=YZ + "2025/10/No.205-1.bmp"),
 dict(YUZA, id="yamagata-yuza-212", key="no-212-takase", place="菅里字菅野", no="No.212", deal="売買・賃貸", price=400, price_text="売却400万円／賃貸 月2万5千円",
      built="1947年（昭和22年。昭和48年に増築）", year=1947, fa=74.91, la=658.0, rooms="1階 和室2・洋室、台所、風呂、トイレ／2階 和室", structure="木造", floors="2階建て",
      util="電気、公共水道、公共下水道、プロパンガス、水洗トイレ", cond=2, cnote="賃貸の場合、修繕の費用は借主負担（掲載による）",
      annex="車庫（屋根つき1台）、隣の畑237㎡（移転は農業委員会の許可が要る）", access="酒田市まで車で10分、国道7号沿い（掲載による）", hazard="資料に記載なし。地図で確認", land_note="ほかに農地9,040㎡も相談で買える（掲載による）",
      setting="village", snote="遊佐町菅里。国道7号沿いの集落", feats=["昭和22年の2階建て", "買っても借りてもいい", "畑つき"],
      eye="昭和22年の小さな2階建てで、買えば400万円、借りれば月2万5千円。国道7号沿いで、酒田まで車で10分。畑もついてくる。",
      must=["212", "400万円", "74.91", "658.0", "昭和22年", "菅里字菅野"],
      images=[YZ + "2026/06/" + f for f in ("gaikan-4.jpg", "genkan-1.jpg", "1Frokazotiku-1.jpg", "1Fwasitu-3.jpg", "1Fwasituzotiku-2.jpg", "1Fyosituzotiku-1.jpg", "2Fwasituzotiku-1.jpg", "daidokoro-3.jpg", "furo-3.jpg", "toire-3.jpg")],
      plan=YZ + "2026/06/212-1.jpg"),
 dict(pref="秋田県", muni="大仙市", gun="", src="ak_daisen", key="p20260630102350", place="角間川町字町頭", no="No.114", deal="売買", price=245, price_text="245万円",
      office="（株）カシータ大曲店（大仙市空き家バンク）", tel="0187-88-8567",
      built="1918年（大正7年）", year=1918, fa=131.89, la=498.23, rooms="7LDK", structure="木造二階建", floors="2階建て",
      util="公営水道、ガス、汲み取りトイレ", cond=2, cnote="資料に補修の記載なし。見学で確認",
      annex="車庫、物置、駐車1台", access="角間川小学校まで約0.7km、飯詰駅まで4.3km、家の前にバス停（掲載による）", hazard="資料に記載なし。地図で確認", land_note="3筆で約150坪（掲載による）",
      setting="village", snote="大仙市角間川町。雄物川沿いの古い商家町", feats=["大正7年の2階建て", "太い柱と梁、続き間", "245万円"],
      eye="大正7年の家で、黒塀に囲まれている。中は太い柱と梁、続き間の和室がそのまま残る。7LDKと大きく、店やアトリエにも向く。245万円。",
      must=["No.114", "245万円", "131.89", "498.23", "大正7年"],
      pdf="https://www.city.daisen.lg.jp/uploads/public/archive_0000006686_00/114.pdf"),
 dict(pref="秋田県", muni="能代市", gun="", src="ak_noshiro", key="11098", place="落合字下大野", no="第7-129号", deal="売買", price=180, price_text="180万円",
      office="ノーベル不動産 能代店（能代市空き家バンク）", tel="0185-74-8163",
      built="1949年（昭和24年。昭和40年に増築）", year=1949, fa=110.0, la=160.88, rooms="6LDK", structure="木造", floors="2階建て",
      util="上水道、LPガス", cond=3, cnote="大幅な補修が要る。費用は入居者負担（掲載による）",
      annex="車庫（1台）、物置、庭", access="向能代小学校まで0.9km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="能代市落合。米代川の北の集落", feats=["昭和24年の2階建て", "6LDK", "180万円"],
      eye="昭和24年に建ち、昭和40年に増築した2階建て。6LDKと部屋が多い。大きく直す必要があり、そのぶん180万円。",
      must=["第7-129号", "180万円", "昭和24年7月", "落合字下大野"],
      pdf="https://www.city.noshiro.lg.jp/up/files/www/sangyo/iju-teiju/akiya-bank/7-129%284%29.pdf", pdf_min=[200, 140]),
]
for q in P:
    q.setdefault("id", {"ym_mogami": "yamagata-shinjo-25007", "ak_daisen": "akita-daisen-114", "ak_noshiro": "akita-noshiro-7-129"}.get(q["src"]))

CREDIT = {"ym_mogami": "もがみ空き家の杜（最上地域空き家活用促進協議会）", "ym_yuza": "遊佐町空き家バンク（遊佐町IJUターンポータル）",
          "ak_daisen": "大仙市空き家バンク", "ak_noshiro": "能代市空き家バンク"}


def text_of(q):
    if q.get("pdf"):
        s = (RAW / "links" / "akpdf.txt").read_text(encoding="utf-8")
        name = q["pdf"].rsplit("/", 1)[1]
        blk = next(b for b in s.split("=== ")[1:] if b.split("\n")[0].endswith(name))
        return blk
    d = json.loads((RAW / "banks" / f"{q['src']}.json").read_text(encoding="utf-8"))["details"]
    return next(x for x in d if x["url"].rstrip("/").endswith(q["key"]))["body"]


def page_url(q):
    d = json.loads((RAW / "banks" / f"{q['src']}.json").read_text(encoding="utf-8"))["details"]
    return next(x for x in d if x["url"].rstrip("/").endswith(q["key"]))["url"]


def check(q):
    bz = Z(re.sub(r"\s+", "", text_of(q)))
    for m in q["must"]:
        assert Z(m).replace(" ", "") in bz, (q["id"], m)
    assert not re.search("交渉中|商談中|成約済|契約済", bz.split("関連記事")[0]), q["id"]
    if q.get("pdf"):  # 一覧ページにも番号と築年が出ていること（受付中の一覧）
        lb = Z(re.sub(r"\s+", "", page_url(q) and next(x for x in json.loads((RAW / "banks" / f"{q['src']}.json").read_text(encoding="utf-8"))["details"] if x["url"].endswith(q["key"]))["body"]))
        assert q["no"].replace("第", "").replace("号", "") in lb, q["id"]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        check(q)
        url = page_url(q)
        if q.get("pdf"):
            ps = {"pdf": q["pdf"]}
            if q.get("pdf_min"):
                ps["pdf_min"] = q["pdf_min"]
        else:
            ps = {"images": [{"url": u, "caption": ""} for u in q["images"]] + [{"url": q["plan"], "caption": "間取り図（元の掲載）", "plan": True}]}
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": url, "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": q.get("floors", ""), "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q.get("pdf"):
            p["pdf"] = q["pdf"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = dict(ps, credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=q.get("pdf") or url, geo_q=geo)
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("yamagata/akita", len(P))


if __name__ == "__main__":
    main()
