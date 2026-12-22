"""三重県の古民家を足す（12/22 の毎日2県）。
県の移住ポータル「美し国みえ 空き家バンク」（県内の市町の空き家バンク物件をまとめた一覧）で「古民家」の印がつく物件と戦前の物件から、
受付中のものを選び、物件ページは各市町の空き家バンクのページ（尾鷲市・熊野市・紀北町・紀宝町・津市）を出典にする。
値は data/raw/banks/mie_ext2.json の本文から手で写し、check() で確かめる。
  python3 scripts/add_mie.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks" / "mie_ext2.json"
C = "2026-12-22"
Z = lambda s: unicodedata.normalize("NFKC", s)
MIE = "三重県"
OW = dict(muni="尾鷲市", src="mie_owase", office="おわせ暮らしサポートセンター（尾鷲市空き家バンク）", tel="")
KM = dict(muni="熊野市", src="mie_kumano", office="熊野市役所 市長公室 企画調整係 空き家バンク担当", tel="")
KH = dict(muni="紀北町", src="mie_kihoku", office="紀北町役場 企画課（空き家バンク）", tel="")
KB = dict(muni="紀宝町", src="mie_kiho", office="紀宝町役場 企画調整課／紀宝町移住定住サポートデスク", tel="0735-33-0334")
TSU = dict(muni="津市", src="mie_tsu", office="津市 美杉総合支所 地域振興課", tel="059-272-8082")
JIM = "i50e4ce9091623eea"  # 熊野市サイトのロゴ

P = [
 dict(OW, id="mie-owase-601", key="/akiya/20846/", place="三木里町", no="物件番号601", deal="売買（定期借家も可）", price=50, price_text="売却50万円／定期借家 月1万円",
      built="不明（市の空き家バンクで「古民家」の物件）", year=None, fa=None, la=None, cond=2, cnote="トイレは水洗に直してある（掲載による）", structure="木造平屋建", rooms="",
      util="水洗トイレ", annex="庭・畑", access="三木里ビーチのすぐ近く", land_note="定期借家は売買を前提にした賃貸。内覧には空き家バンクの利用登録が要る。住所は登録後に知らされる",
      must=["601", "50万円", "三木里町", "古民家", "水洗トイレ"], setting="village", snote="尾鷲市南部の三木里。海水浴場の近く",
      feats=["古民家の平屋", "50万円", "三木里ビーチの近く"],
      eye="市が「雰囲気のよい古民家」と書く平屋で、トイレは水洗に直してある。売るなら50万円、売買を前提にした定期借家なら月1万円。三木里の浜がすぐそば。築年は掲載にないので、内覧で建物の古さを確かめること。",
      imgs=lambda u: [x for x in u if "bno601-" in x], plan=lambda u: [x for x in u if x.endswith("/2026/05/madori.jpg")]),
 dict(KM, id="mie-kumano-225", key="%E3%81%8B%E3%81%AA%E3%82%84%E3%81%BE/", place="金山町", no="空き家バンク225", deal="賃貸", price=None, price_text="月3万円（賃貸）",
      built="1926年（大正15年）", year=1926, fa=None, ba=106, la=462.8, cond=3, cnote="建物全体の修繕が必要。浴槽にひび、トイレは別棟（掲載による）", structure="木造平屋建",
      rooms="", util="汲み取りトイレ（別棟）", annex="昭和61年築の離れ、駐車場1台（狭い）、家の前に家庭菜園", access="熊野市の市街地に近い山あい",
      land_note="売買の内容によっては農地がつく", must=["225", "3万円", "大正15年", "462.8", "106"], setting="village", snote="熊野市金山町の高台。ミカン畑に囲まれる",
      feats=["大正15年の平屋", "月3万円で借りられる", "離れつき"],
      eye="大正15年の平屋を月3万円で借りられる。ミカン畑を見下ろす高台で、昭和61年の離れがつく。浴槽にひびがあり、トイレは別棟なので、住む前の手直しを前提に考えること。駐車場は狭い。",
      imgs=lambda u: [x for x in u if "jimcdn" in x and JIM not in x and "/transf/none/" not in x], plan=lambda u: [x for x in u if "/transf/none/" in x]),
 dict(KM, id="mie-kumano-212", key="%E3%81%82%E3%81%9F%E3%81%97%E3%81%8B/", place="新鹿町", no="空き家バンク212", deal="売買", price=650, price_text="650万円",
      built="1926年（大正15年）", year=1926, fa=None, ba=113.04, la=380.16, cond=1, cnote="浄化槽で水洗トイレ。母屋は古いが手入れされている（掲載による）", structure="木造平屋建（増築部は2階建て）",
      rooms="", util="合併浄化槽、水洗トイレ、外シャワー", annex="2階建ての増築部、駐車場1〜2台", access="新鹿海水浴場まで直線で約600m",
      land_note="", must=["212", "650万円", "1926年", "380.16", "113.04"], setting="village", snote="熊野市新鹿町の高台。海水浴場まで600m",
      feats=["大正15年の平屋", "所有者の山の木で建てた家", "海の近くの高台"],
      eye="所有者の山から切り出した木で建てた大正15年の家で、2階建ての増築部がつく。浄化槽と水洗トイレがあり、海から上がって使える外シャワーもある。高台なので津波の心配が少ない。",
      imgs=lambda u: [x for x in u if "jimcdn" in x and JIM not in x and "/transf/none/" not in x], plan=lambda u: [x for x in u if "/transf/none/" in x]),
 dict(KM, id="mie-kumano-218", key="%E3%81%84%E3%81%8F%E3%81%9B%E3%81%84/", place="育生町", no="空き家バンク218", deal="売買", price=None, price_text="応相談",
      built="不明（市の掲載に「古民家の骨組み」とある）", year=None, fa=None, ba=35.37, la=307.43, cond=3, cnote="室内にトイレがなく、風呂も使えない。床の補強が要る（掲載による）",
      structure="木造平屋建", rooms="", util="トイレなし", annex="畑348㎡、山林3,965㎡。駐車場なし", access="国道から離れた山あいの小さな集落",
      land_note="家の裏が急斜面で、増改築には許可の申請が要る場合がある", must=["218", "応相談", "307.43", "35.37", "3965"], setting="woods", snote="熊野市育生町の山の集落",
      feats=["古民家の骨組み", "畑と山林つき", "直して住む前提"],
      eye="山あいの小さな集落の平屋で、畑と4,000㎡近い山林がつく。トイレも風呂も新しく作るところからで、床も直す。直して住むことを楽しめる人向け。裏が急斜面なので、増改築の前に市へ確かめること。",
      imgs=lambda u: [x for x in u if "jimcdn" in x and JIM not in x and "/transf/none/" not in x], plan=lambda u: [x for x in u if "/transf/none/" in x]),
 dict(KH, id="mie-kihoku-261", key="No261hp.pdf", place="船津", no="空き家登録番号261", deal="売買", price=100, price_text="100万円",
      built="1923年（大正12年）", year=1923, fa=106.92, la=209.48, cond=2, cnote="修繕は多少必要。電気温水器は交換が必要。離れは老朽化で使えない（掲載による）", structure="木造瓦葺平家建",
      rooms="DK9帖、和室8・6・4.5・3帖、洋室6・4帖", util="上水道、プロパンガス（コンロだけ）、簡易水洗（洋式）、電気温水器", annex="小屋裏収納、離れ（使用不可）", access="駅まで1.5km、バス停0.2km",
      land_note="面積は登記上の数値で、現況を優先", must=["261", "1000000円", "大正12年", "209.48", "106.92"], setting="village", snote="紀北町船津。海抜5.7m",
      feats=["大正12年の平屋", "100万円", "部屋数が多い"],
      eye="大正12年の瓦葺きの平屋が100万円。部屋数が多く、修繕は多少で済むと町は書いている。海抜5.7mの土地なので、ハザードマップで津波の想定を見ておくこと。",
      pdf_photos=True),
 dict(KB, id="mie-kiho-3", key="003udono/", place="鵜殿", no="No.3", deal="売買", price=200, price_text="200万円",
      built="1912年（大正元年）", year=1912, fa=125.26, la=None, cond=2, cnote="電気・水道はすぐ使える。合併浄化槽で水洗トイレ（掲載による）", structure="木造2階建",
      rooms="9K", util="上水道、合併処理浄化槽、水洗（洋式）、プロパンガス、灯油風呂", annex="駐車場なし", access="町役場のある鵜殿の町なか",
      land_note="面積は1階115.36㎡、2階9.9㎡", must=["No.3", "200万円", "大正元年", "115.36", "9.9", "9K"], setting="town", snote="紀宝町鵜殿の路地",
      feats=["大正元年の家", "9Kで部屋が多い", "すぐ使える水回り"],
      eye="大正元年の家で、平屋に小さな2階が載る。9Kと部屋が多く、電気と水道はすぐ使え、トイレは浄化槽の水洗。駐車場がないので、車を置く場所を町に聞くこと。",
      imgs=lambda u: [x for x in u if "/2024/05/003_" in x], plan=lambda u: [x for x in u if x.endswith("0031F.jpg") or x.endswith("0032F.jpg")]),
 dict(TSU, id="mie-tsu-b298", key="1011591.html", place="美杉町下之川", no="物件番号B-298", deal="売買", price=None, price_text="相談後決定",
      built="不明（市の掲載に「古民家(平屋)・蔵(2階)を改修」とある）", year=None, fa=125.77, la=494.13, cond=1, cnote="古民家と蔵を改修済み（掲載による）", structure="木造平屋瓦葺（蔵は2階）",
      rooms="5LDK", util="", annex="2階建ての蔵", access="津市の美杉地域", land_note="一戸建て（併用住宅）。売主と直接交渉",
      must=["B-298", "募集中", "125.77", "494.13", "古民家"], setting="village", snote="津市美杉町下之川。雲出川の上流",
      feats=["改修済みの古民家と蔵", "カフェや民泊向き", "敷地494㎡"],
      eye="古民家の平屋と2階建ての蔵を改修してあり、市はカフェや民泊に向くと書いている。台所が二つあるので、住まいと店を分けやすい。価格は相談で決まる。",
      imgs=lambda u: [x for x in u if "/001/011/591/" in x and x.endswith(".jpg") and "360" not in x and "madori" not in x], plan=lambda u: [x for x in u if x.endswith("298madorizu.jpg")]),
]

CREDIT = {"mie_owase": "尾鷲市空き家バンク（おわせ暮らしサポートセンター）", "mie_kumano": "熊野市空き家バンク（くまの移住ネット）", "mie_kihoku": "紀北町空き家バンク",
          "mie_kiho": "紀宝町空き家バンク（きほうぐらし）", "mie_tsu": "津市空き家情報バンク"}


def raw():
    d = json.loads(RAW.read_text(encoding="utf-8"))
    return d["details"]


def find(dets, key):
    for r in dets:
        if r["url"].endswith(key):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    dets = raw()
    for q in P:
        r = find(dets, q["key"])
        check(q, r["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        lnote = q["land_note"]
        if q.get("ba"):
            lnote = f"建築面積{q['ba']:g}㎡（延床面積は掲載なし）。" + lnote
        p = {"id": q["id"], "pref": MIE, "muni": q["muni"], "place": q["place"], "geo_q": MIE + q["muni"] + place, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": lnote, "law": "", "checked": C}
        if r["url"].lower().endswith(".pdf"):
            p["pdf"] = r["url"]
        if q["muni"] == "尾鷲市":
            p["loc_note"] = "尾鷲市の空き家バンクは利用登録の前に住所を出さないので、地図の円は三木里町の中心に置いた。物件の場所そのものではない。"
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if q.get("pdf_photos"):
            ph = {"pdf": r["url"], "plan_pages": [r["url"]], "plan_page_nums": [0]}
        else:
            u = list(dict.fromkeys(r.get("imgs", [])))
            pl = q["plan"](u)
            assert pl, (q["id"], "plan")
            big = lambda x: x.replace("dimension=150x150:mode=crop:", "dimension=1200x1200:")  # 熊野市サイトの写真一覧は150pxの切り抜きなので大きい版にする
            ph = {"images": [{"url": big(x), "caption": ""} for x in dict.fromkeys(q["imgs"](u))] + [{"url": x, "caption": "間取り図（元の掲載）", "plan": True} for x in pl]}
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の物件ページ", credit_url=r["url"], geo_q=p["geo_q"])
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("mie", len(P))


if __name__ == "__main__":
    main()
