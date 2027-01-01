"""宮城県・岩手県の古民家を足す（1/1 の毎日2県）。
宮城：登米市空き家情報バンク（mg_tome、一覧 akiyabank/index.html と物件ごとの概要PDF。交渉中は一覧に「現在交渉中」）。
  七ヶ宿町空き家バンク（mg_shichi、しちかしゅ暮らし its/news.cgi?act=house と物件PDF）。
岩手：住田町空き家バンク（iw_sumita、docs/2015022400439 と物件PDF）。八幡平市空き家バンク（iw_hachi、site/ijyu-4/1816.html と物件PDF）。
間取り図はPDFの中に描かれているので、fetch_photos の plan_clip でページの一部だけを切り出す。
  python3 scripts/add_miyagi_iwate.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw"
C = "2027-01-01"
Z = lambda s: unicodedata.normalize("NFKC", s)
TD = "https://www.city.tome.miyagi.jp/jyutakutoshi/shisejoho/ijuteju/bank/akiyabank/documents/"
TOME = dict(pref="宮城県", muni="登米市", gun="", src="mg_tome", office="登米市 建設部 住宅都市整備課 住宅係（空き家情報バンク）", tel="0220-34-2316",
            list_url="https://www.city.tome.miyagi.jp/jyutakutoshi/shisejoho/ijuteju/bank/akiyabank/index.html")
SHI = dict(pref="宮城県", muni="七ヶ宿町", gun="刈田郡", src="mg_shichi", office="七ヶ宿町 ふるさと振興課 企画係（空き家バンク）", tel="0224-37-2194",
           list_url="https://www.town.shichikashuku.miyagi.jp/its/news.cgi?act=house")

P = [
 dict(TOME, id="miyagi-tome-110", pdf=TD + "no110_gaiyou202608.pdf", place="中田町上沼字新田", no="物件番号110", deal="売買", price=890, price_text="890万円",
      built="明治20年頃", year=1887, fa=184.49, la=2348.06, rooms="5K（和室5）", structure="木造平屋建", floors="平屋",
      util="上下水道、水洗トイレ、灯油", cond=2, cnote="屋根・天井・トイレの修繕が要る。建物は未登記。現状渡し（掲載による）",
      annex="物置、駐車5台、隣に畑", access="中田庁舎まで車で約3分、上沼小学校まで車で約9分（掲載による）", hazard="資料に記載なし。地図で確認", land_note="非線引区域・無指定。敷地は約710坪（掲載による）",
      setting="village", snote="登米市中田町上沼。北上川沿いの田園", feats=["明治20年頃の平屋", "敷地710坪", "和室5間"],
      eye="明治20年頃に建った平屋で、和室が5つ並ぶ。敷地は710坪あり、隣は畑。屋根と天井は直す必要がある。890万円。",
      must=["110", "890万円", "184.49", "2348.06", "明治20年頃", "中田町上沼字新田"], plan_nums=[1], clip=[0.05, 0.26, 0.45, 0.6]),
 dict(TOME, id="miyagi-tome-14", pdf=TD + "no14_gaiyou202608_1.pdf", place="南方町大袋浦", no="物件番号14", deal="売買", price=400, price_text="400万円",
      built="1949年（昭和24年。昭和45年頃に増築）", year=1949, fa=119.83, la=631.61, rooms="6K", structure="木造平屋建", floors="平屋",
      util="電気、上水道、プロパンガス、汲み取りトイレ（屋外にも便所）", cond=3, cnote="入居には修繕が要る。建物は未登記。現状有姿での売買（掲載による）",
      annex="倉庫（75.18㎡）、物置、畑（475㎡）、駐車スペース", access="南方小学校まで車で約5分、瀬峰駅まで車で約13分（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="登米市南方町。田んぼの広がる集落", feats=["昭和24年の平屋", "倉庫と畑つき", "400万円"],
      eye="昭和24年の平屋に、75㎡の倉庫と475㎡の畑がつく。6Kと部屋は多い。住むには手を入れる必要がある。",
      must=["14", "400万円", "119.83", "631.61", "昭和24年", "南方町大袋浦"], plan_nums=[1], clip=[0.05, 0.03, 0.46, 0.57]),
 dict(TOME, id="miyagi-tome-41", pdf=TD + "no41_gaiyou202608.pdf", place="津山町横山", no="物件番号41", deal="売買", price=None, price_text="要相談（50万〜100万円）",
      built="昭和20年頃（築年は不明）", year=1945, fa=86.77, la=954.61, rooms="5K（和室、台所、店舗跡）", structure="木造杉皮葺平屋建", floors="平屋",
      util="電気、上水道、プロパンガス、汲み取りトイレ（下水道へつなぐ工事が要る）", cond=3, cnote="天井・床などの改修が要る。一部は老朽化で使えない（掲載による）",
      annex="作業場兼倉庫、附属建物（計23.85㎡）、駐車スペース", access="道の駅津山もくもくランドまで車で約7分（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="woods", snote="登米市津山町横山。杉の山に囲まれた集落", feats=["杉皮葺きの平屋", "店舗跡のある間取り", "50万〜100万円で相談"],
      eye="杉皮葺きの平屋で、昭和20年頃の建物。店だった部屋が残る。傷んだ部分もあり、価格は50万〜100万円で相談できる。",
      must=["41", "要相談", "86.77", "954.61", "昭和20年頃", "津山町横山"], plan_nums=[0], clip=[0.1, 0.6, 0.74, 0.84]),
 dict(SHI, id="miyagi-shichikashuku-06-3", pdf="https://www.town.shichikashuku.miyagi.jp/its/files/1779261701.pdf", place="関", no="登録番号06-3", deal="売買", price=200, price_text="200万円（応相談）",
      built="明治20年頃", year=1887, fa=132, la=1049, rooms="台所、居間、和室4、風呂、トイレ2", structure="木造平屋建", floors="平屋",
      util="電気、簡易水道、LPガス、水洗トイレ（下水道）", cond=2, cnote="多少の修繕が要る（掲載による）",
      annex="倉庫（2階建て、約40㎡）、車庫、駐車2台、数年耕していない畑", access="国道113号に面する（掲載による）", hazard="資料に記載なし。地図で確認", land_note="",
      setting="village", snote="七ヶ宿町関。蔵王の南、街道沿いの山あいの集落", feats=["明治20年頃の平屋", "国道113号沿い", "200万円"],
      eye="明治20年頃の平屋で、大きな屋根は板金で覆われている。和室が4つ、倉庫と車庫と畑つき。200万円で、価格は相談できる。",
      must=["06-3", "200万円", "132m2", "1,049m2", "明治20年頃", "七ヶ宿町字関"], plan_nums=[0], clip=[0.08, 0.29, 1.0, 0.52]),
 dict(SHI, id="miyagi-shichikashuku-07-1", pdf="https://www.town.shichikashuku.miyagi.jp/its/files/1748226280.pdf", place="関", no="登録番号07-1", deal="売買", price=250, price_text="250万円（応相談）",
      built="1935年（昭和10年。昭和50年に増築）", year=1935, fa=114.29, la=175.66, rooms="1階 店舗、台所、居間、和室、風呂、トイレ／2階 和室2", structure="木造二階建", floors="2階建て",
      util="電気、簡易水道・井戸、LPガス、水洗トイレ（下水道）", cond=1, cnote="補修はいらない（掲載による）。家財は売主が処分する",
      annex="倉庫", access="資料に距離の記載なし", hazard="資料に記載なし。地図で確認", land_note="",
      setting="town", snote="七ヶ宿町関。町の中心の街道沿い", feats=["昭和10年の店と住まい", "補修いらず", "250万円"],
      eye="昭和10年の2階建てで、1階に店舗が残る。補修はいらないと掲載にある。街道沿いで、店を開くにも向く。",
      must=["07-1", "250万円", "114.29", "175.66", "昭和10年", "七ヶ宿町字関"], plan_nums=[0], clip=[0.08, 0.29, 1.0, 0.52]),
 dict(pref="岩手県", muni="住田町", gun="気仙郡", src="iw_sumita", id="iwate-sumita-26", pdf="https://www.town.sumita.iwate.jp/docs/2015022400439/files/akiya26-2.pdf",
      list_url="https://www.town.sumita.iwate.jp/docs/2015022400439/", office="住田町 企画財政課 企画調査係（空き家バンク）", tel="0192-46-2114",
      place="上有住字西野", no="物件No.026", deal="売買", price=100, price_text="100万円（土地と建物）",
      built="明治42年（昭和27年に改修）", year=1909, fa=250, la=650, rooms="和室10畳・10畳・15畳・10畳、洋室、台所、物置、風呂、トイレ", structure="木造平屋建て（一部2階）", floors="平屋（一部2階）",
      util="自家水道、プロパンガス、汲み取りトイレ、町営光ファイバー", cond=2, cnote="屋内の水道管、床と引き戸の補修が要る。費用は申込者の負担（掲載による）",
      annex="田1,249㎡、畑35㎡、駐車15台ほど、家財あり", access="西野バス停まで約0.1km、遠野市役所まで約16km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="面積は約（掲載による）",
      setting="village", snote="住田町上有住。遠野に近い山あいの集落", feats=["明治42年の古民家", "田畑つき", "100万円"],
      eye="明治42年に建った古民家で、大きな屋根が残る。15畳を含む広い和室が続き、屋根裏もある。田畑つきで100万円。",
      must=["No.026", "100万円", "明治42年", "上有住字西野", "650", "250"], plan_nums=[0], clip=[0.02, 0.66, 0.99, 0.93]),
 dict(pref="岩手県", muni="八幡平市", gun="", src="iw_hachi", id="iwate-hachimantai-25006", pdf="https://www.city.hachimantai.lg.jp/uploaded/attachment/25715.pdf",
      list_url="https://www.city.hachimantai.lg.jp/site/ijyu-4/1816.html", office="福商（八幡平市空き家バンクの担当仲介者）", tel="0195-76-3867",
      place="松尾寄木", no="登録番号25006", deal="売買", price=180, price_text="180万円",
      built="1950年（昭和25年）", year=1950, fa=127.73, la=1102.51, rooms="6DK", structure="木造亜鉛メッキ鋼板ぶき平屋建て", floors="平屋",
      util="電気、上水道、プロパンガス、灯油、くみ取りトイレ", cond=3, cnote="屋根・外壁・畳・天井・浴室・ボイラーの補修が要る。現況渡し（掲載による）",
      annex="物置・小屋、農地、原野、駐車2台", access="寄木小学校まで89m、JR花輪線北森駅まで4.6km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="都市計画区域外。農地は仲介者か農業委員会に確認（掲載による）",
      setting="village", snote="八幡平市松尾寄木。岩手山の北の高原の集落", feats=["昭和25年の平屋", "敷地1,102㎡と農地", "180万円"],
      eye="昭和25年の平屋で、敷地は1,100㎡あり農地もつく。小学校が目の前。屋根から風呂まで直すところは多い。180万円。",
      must=["25006", "180万円", "127.73", "1,102.51", "昭和25年", "松尾寄木"], plan_nums=[1], clip=[0.02, 0.06, 0.98, 0.5], pdf_min=[200, 140]),
]

CREDIT = {"mg_tome": "登米市空き家情報バンク", "mg_shichi": "七ヶ宿町空き家バンク（しちかしゅ暮らし）", "iw_sumita": "住田町空き家バンク", "iw_hachi": "八幡平市空き家バンク"}


def det(q):
    d = json.loads((RAW / "banks" / f"{q['src']}.json").read_text(encoding="utf-8"))
    return d, next(x for x in d["details"] if x["url"] == q["pdf"])


def check(q):
    d, r = det(q)
    bz = Z(re.sub(r"\s+", "", r["body"]))
    for m in q["must"]:
        assert Z(m).replace(" ", "") in bz, (q["id"], m)
    lb = Z(re.sub(r"\s+", "", d["list"][0]["body"]))
    seg = lb.split(q["place"].replace("字", "")[:3])
    assert q["pdf"].rsplit("/", 1)[1] or True
    n = re.sub(r"^(物件番号|登録番号|物件No\.0*)", "", q["no"])
    assert n in lb, (q["id"], "一覧に番号なし")
    i = lb.find(q["place"][:4])
    assert "交渉中" not in lb[i:i + 60], (q["id"], "交渉中")


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        check(q)
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": q["list_url"], "pdf": q["pdf"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": q["floors"], "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        ps = {"pdf": q["pdf"], "pdf_min": q.get("pdf_min", [240, 160]), "plan_pages": [q["pdf"]], "plan_page_nums": q["plan_nums"], "plan_clip": q["clip"]}
        phs["props"][p["id"]] = dict(ps, credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=q["pdf"], geo_q=geo)
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("miyagi/iwate", len(P))


if __name__ == "__main__":
    main()
