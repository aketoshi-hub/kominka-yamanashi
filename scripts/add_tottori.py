"""鳥取県の古民家を足す（第4弾）。県の定住機構の「市町が提供する空き家バンク」一覧からたどった市町のバンクで、
戦前（昭和25年まで）の家と、建築年不詳でも市が古民家と書いている家だけを選んだ。
倉吉市（くらよし空き家バンク）5件、八頭町（町の空き家バンクを運営する一般社団法人YYP）2件、北栄町1件。
値は data/raw/banks/tt_*.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
八頭町の写真は遅れて読み込まれるので取得の本文に出ない。物件ページから拾った画像の名前をここに書いた。
倉吉市の写真は小さい版（_s）しかページにないので、大きい版（_s を外した名前）を先に試す。
  python3 scripts/add_tottori.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "鳥取県"
C = "2026-12-11"
Z = lambda s: unicodedata.normalize("NFKC", s)
KS = "https://www.city.kurayoshi.lg.jp/secure/"
YU = "https://www.yyp.or.jp/wp-content/uploads/"

KURA = dict(muni="倉吉市", src="tt_kurayoshi", office="倉吉市 しごと定住促進課（くらよし空き家バンク）", tel="0858-27-0501")
YAZU = dict(muni="八頭町", src="tt_yazu", office="一般社団法人YYP（八頭町の空き家バンク窓口）", tel="080-3878-3658")
HOKU = dict(muni="北栄町", src="tt_hokuei", office="北栄町 観光交流課", tel="0858-37-3158")


def kimgs(folder, names, plan_i=1):
    out = []
    for i, n in enumerate(names):
        big = re.sub(r"_s(_t)?(\.\w+)$", r"\2", n)
        im = {"url": KS + folder + "/" + n, "try": [KS + folder + "/" + big], "caption": ""}
        if i == plan_i:
            im.update(caption="間取り図（元の掲載）", plan=True)
        out.append(im)
    return out


P = [
 dict(KURA, key="9252.htm", no="309", id="tottori-kurayoshi-309", place="関金町関金宿", deal="売買", price=200, price_text="200万円（賃貸も相談可）",
      built="1948年（昭和23年）", year=1948, fa=126.3, la=365.08, cond=2, cnote="掲載の補修は「多少の補修必要」", structure="木造かわら葺2階建",
      util="電気、プロパンガス、上水道、公共下水道、風呂（ガス）、水洗トイレ", annex="庭、駐車場2台",
      access="「関金温泉」バス停まで約230m、JR倉吉駅まで約16km", land_note="再建築不可（条件付きで可）。賃貸の場合は2階を使えない（市の掲載による）",
      must=["126.3", "365.08", "200万円", "1948年", "物件番号:309"], setting="town", snote="関金温泉の宿場町。温泉まで約250m",
      feats=["昭和23年の木造2階建て", "関金温泉まで約250m", "200万円、賃貸も相談可"],
      eye="1948年の木造2階建てが関金温泉の宿場町にある。温泉まで250m、コンビニまで250m、小学校と中学校も1km余り。2階は屋根裏部屋で、庭で野菜も作れる。再建築は条件付きでしかできないので、今の建物を直して使う前提で見ること。",
      imgs=kimgs("9792", ["top142_s.JPG", "1madori140_s.jpg"] + [f"{i}_s.JPG" for i in range(2, 14)]),
      card="https://www.city.kurayoshi.lg.jp/secure/9792/物件カードNO.309関金宿(売買）.pdf"),
 dict(KURA, key="13130.htm", no="358", id="tottori-kurayoshi-358", place="関金町堀", deal="売買", price=1050, price_text="1,050万円",
      built="1946年（昭和21年）、平成25年耐震改修", year=1946, fa=135.5, la=412.64, cond=1, cnote="掲載の補修は「補修不要」", structure="木造瓦葺2階建",
      util="電気、プロパンガス、上水道、集落排水、風呂（ガス給湯器）、水洗トイレ", annex="土蔵、庭、駐車場1〜2台",
      access="「山守小学校前」バス停まで約120m、JR倉吉駅まで約21km", land_note="土砂災害警戒区域内（市の掲載による）",
      must=["135.5", "412.64", "1050万円", "1946年", "物件番号:358"], setting="village", snote="関金町堀の山あい。渓流釣りの場所が歩いて行ける",
      feats=["昭和21年の家、室内リフォーム済み", "平成25年に耐震改修", "土蔵つき、1,050万円"],
      eye="1946年の家で、平成25年に耐震改修、令和6年に外壁を直し、室内もリフォームしてある。補修は不要とされていて、全部屋に照明がつく。土蔵があり、渓流釣りの場所まで歩いて行ける。改修を済ませた古い家に、すぐ住みたい人向け。土砂災害警戒区域の中なので、裏山の様子は見学で確かめること。",
      imgs=kimgs("14560", ["top358_s.JPG", "madori358_s.jpg", "1_s.JPG"] + [f"{i}_s.JPG" for i in range(2, 13)], plan_i=1),
      card="https://www.city.kurayoshi.lg.jp/secure/14560/物件カードNo.358.pdf"),
 dict(KURA, key="12000.htm", no="330", id="tottori-kurayoshi-330", place="山根", deal="売買", price=250, price_text="250万円",
      built="不詳（推定築100年以上）", year=None, fa=162.64, la=499.16, cond=2, cnote="掲載の補修は「補修必要」",
      util="電気、プロパンガス、上水道、公共下水道、風呂（灯油）、水洗トイレ", annex="2階建ての倉庫（外トイレあり）、庭、駐車場4台",
      access="JR倉吉駅まで約1.0km、「山根パープルタウン前」バス停まで約650m", land_note="上水道管について注意事項あり（市の掲載による）",
      must=["162.64", "499.16", "250万円", "推定築100年以上", "物件番号:330"], setting="town", snote="山根。倉吉駅まで約1km",
      feats=["推定築100年以上の古民家", "倉吉駅まで約1km", "倉庫と庭つき、250万円"],
      eye="市が「風格ある古民家」と書く、推定築100年以上の家。倉吉駅まで1km、スーパーも病院も1km以内にある。10年空いていて補修は要る。敷地に2階建ての倉庫があり、車は4台置ける。上水道管に注意事項があると書かれているので、中身を市に聞いてから見学に行くこと。",
      imgs=kimgs("13104", ["TOP_s.jpg", "間取り図_s.jpg"] + [f"{i}_s.jpg" for i in range(1, 13)]),
      card="https://www.city.kurayoshi.lg.jp/secure/13104/物件カード(No.330） 1.pdf"),
 dict(KURA, key="11963.htm", no="340", id="tottori-kurayoshi-340", place="福山", deal="売買", price=320, price_text="320万円",
      built="1912年（明治45年）", year=1912, fa=132.23, la=369.45, cond=2, cnote="掲載の補修は「修繕必要」", structure="木造瓦葺平屋建",
      util="電気、プロパンガス、上水道、浄化槽、風呂（灯油）", annex="庭、駐車場2台",
      access="「診療所前」バス停まで約70m、JR倉吉駅まで約14.1km", land_note="増築部分あり（未登記）。隣接する道路が狭い（市の掲載による）",
      must=["132.23", "369.45", "320万円", "1912年", "物件番号:340"], setting="village", snote="福山の集落。診療所前のバス停まで70m",
      feats=["明治45年の木造瓦葺の平屋", "広縁と裏の広い庭", "320万円"],
      eye="1912年の平屋で、和室が5つと広縁、裏に広い庭がある。階段のない暮らしができる古い家は少ない。バス停まで70m、郵便局まで950m。増築部分は登記されていないので、買う前に登記をどうするか仲介業者と詰めること。",
      imgs=kimgs("13061", ["top_s.jpg", "福山_s_t.jpg"] + [f"{i}_s.jpg" for i in range(1, 13)]),
      card="https://www.city.kurayoshi.lg.jp/secure/13061/物件カード(福山）.pdf"),
 dict(KURA, key="6510.htm", no="3", id="tottori-kurayoshi-3", place="下余戸", deal="売買", price=250, price_text="250万円",
      built="1923年（大正12年）", year=1923, fa=140.82, la=370.24, cond=3, cnote="掲載の補修は「大規模な補修必要あり」", structure="木造瓦葺2階建",
      util="電気、プロパンガス、水道（井戸あり）、汲み取りトイレ", annex="蔵、土間、井戸、裏の畑",
      access="JR倉吉駅から約2.2km、「八ツ屋」バス停まで約1km", land_note="家までの道が狭い（市の掲載による）",
      must=["140.82", "370.24", "250万円", "1923年", "物件番号:3"], setting="village", snote="下余戸。倉吉駅から約2.2km",
      feats=["大正12年の古民家", "蔵・土間・井戸がある", "250万円"],
      eye="1923年の古民家に、蔵と土間と井戸が残る。裏に畑があり、倉吉駅から2.2km、小学校まで290m。トイレは汲み取りで、補修は大規模に要ると書かれている。水回りを全部入れ直す前提で、土間と蔵をどう生かすかを考える家。家までの道が狭いので、工事車両が入れるかも確かめること。",
      imgs=kimgs("6458", ["top_s.jpg", "2madori_s_t.jpg", "1_s.jpg"] + [f"{i}_s.jpg" for i in range(3, 14)]),
      card="https://www.city.kurayoshi.lg.jp/secure/6458/物件カードno.3下余戸.pdf"),
 dict(YAZU, key="bukken202/", no="No.202", id="tottori-yazu-202", place="皆原", deal="賃貸", price=None, price_text="賃貸 月3万円（応相談）",
      built="1911年（明治44年）", year=1911, fa=152.06, la=1365.79, cond=2, cnote="掲載の補修は「多少の修繕が必要」（入居者負担）", structure="木造2階建て",
      util="電気、プロパンガス、上水道（一部井戸）、下水道、風呂（ガス）、水洗トイレ", annex="離れ、蔵、車庫、庭、田畑",
      access="徳丸駅まで1.6km", land_note="土砂災害警戒区域（地すべり）。庭の管理をきちんとできる人が条件（YYPの掲載による）",
      must=["152.06", "1365.79", "30000円", "1911年", "No.202"], setting="village", snote="八頭町皆原。徳丸駅まで1.6km",
      feats=["明治44年の8DK", "離れと蔵と車庫つき", "賃貸 月3万円"],
      eye="明治時代の古民家を月3万円で借りられる。8DKの母屋に増築部、離れ、蔵、車庫がつき、車は6台以上置ける。ペットも飼える。残っている家財は使ってよく、要らないものは所有者が処分する。庭の手入れをきちんとすることが貸す条件になっている。",
      imgs=[{"url": YU + "2026/06/" + n, "caption": ""} for n in ["5d033224739e902c9fc5d0e75ccbd083.jpg", "b5b2b7988ee9b4716a350a06aa09c2a0.jpg", "92702192a564015695a3fc287fa8f1e8.jpg", "DK1.jpg",
            "2feb52f18e3b5f73b9033e4ca0569cc9.jpg", "aa8aeb949c16bc37463cf82b4c0c51b1.jpg", "a8f966dc491fb3ab147e95ea61f15127.jpg", "8d8d5a0a3933c6dbf8a0a1a5e7c508f0.jpg", "5b0d162990eb29b1bae234b41704f64c.jpg"]]
           + [{"url": YU + "2026/06/5e24008e00fe51bd1db327c9b83c8c9f.jpg", "caption": "間取り図（元の掲載）", "plan": True}]),
 dict(YAZU, key="bukken177/", no="No.177", id="tottori-yazu-177", place="中", deal="売買", price=800, price_text="800万円",
      built="1941年（昭和16年）、平成14年全面リフォーム", year=1941, fa=228.75, la=961.36, cond=1, cnote="掲載の補修は「不要」", structure="木造2階建",
      util="電気、上下水道、風呂（灯油）、水洗トイレ", annex="庭、畑、駐車場3台",
      access="丹比駅まで2.4km", land_note="建物は未登記。土砂災害警戒区域（急傾斜地）。集落の付き合いをきちんとできる人が条件（YYPの掲載による）",
      must=["228.75", "961.36", "800万円", "1941年", "No.177"], setting="village", snote="八頭町中。丹比駅まで2.4km",
      feats=["昭和16年の家、平成14年に全面リフォーム", "広縁と小屋裏の収納", "800万円"],
      eye="1941年の家を平成14年に床、壁、台所、トイレ、風呂、洗面まで全面リフォームしてある。補修は不要とされている。広縁が長く、小屋裏がまるごと収納になる。建物は登記されていないので、買うときの登記の段取りを先に聞いておくこと。集落の付き合いができる人、と条件がついている。",
      imgs=[{"url": YU + "2025/11/" + n, "caption": ""} for n in ["7a70c46bac5e25ad566d41aeb0cf3ed4.jpg", "7710288b88304b33a7d5e0f10c135fbc.jpg", "367eacec7f75b89bfa998edd0c4c2a20.jpg", "b5b2b7988ee9b4716a350a06aa09c2a0.jpg",
            "987de1327d3ff0a7cb86f372111ade1b.jpg", "92702192a564015695a3fc287fa8f1e8.jpg", "DK1.jpg", "8fb820d75200d276851f973d4289aa7e.jpg", "290b7b9d29e999ef61d8c1abe583dae8.jpg",
            "9a486262c17bf2ea35fc643f6d219c00.jpg", "cd1be11988e2f40debcfaa6a2e36a8bd.jpg", "0fb378c0cb427428eb5e2fdbac33e25f.jpg"]]
           + [{"url": YU + "2025/11/f8c5159a220a874fca1c0ad0de87df1f.jpg", "caption": "間取り図（元の掲載）", "plan": True}]),
 dict(HOKU, key="/1786.html", no="No.63", id="tottori-hokuei-63", place="大谷（由良地区）", deal="売買", price=300, price_text="300万円",
      built="築100年以上", year=None, fa=None, la=889.96, cond=3, cnote="掲載の補修は「大幅な補修必要」", structure="木造2階建て",
      util="電気、プロパンガス、上水道、水洗トイレ", annex="畑（約536㎡）、山林（約257㎡）、駐車場",
      access="JR由良駅まで3.3km", land_note="平成28年の地震による損傷が屋内外にある（町の掲載による）。延床面積の記載はない",
      must=["889.96", "300万円", "築100年以上", "No.63", "10LDK"], setting="village", snote="由良地区の大谷。由良駅まで3.3km",
      feats=["築100年以上の10LDK", "畑と山林つき", "300万円"],
      eye="築100年以上の2階建てで、10LDKと部屋が多い。畑536㎡と山林257㎡がつく。平成28年の鳥取県中部地震で屋内外に傷みが出ていて、補修は大幅に要る。構造の傷みを専門家に見てもらってから、直すか決めること。",
      imgs=[{"url": f"https://www.e-hokuei.net/uploaded/image/{n}.jpg", "caption": ""} for n in range(2832, 2838)]
           + [{"url": "https://www.e-hokuei.net/uploaded/image/2831.png", "caption": "間取り図（元の掲載）", "plan": True}]),
]


def raw(src, key):
    d = json.loads((RAW / f"{src}.json").read_text(encoding="utf-8"))
    for r in d["details"]:
        if r["url"].endswith(key):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    for k in ("fa", "la"):
        if q.get(k):
            assert f'{q[k]:.2f}'.rstrip("0").rstrip(".") in bz, (q["id"], k)


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    credit = {"tt_kurayoshi": "くらよし空き家バンク（倉吉市）", "tt_yazu": "八頭町空き家バンク（一般社団法人YYP）", "tt_hokuei": "北栄町 空き家情報バンク"}
    for q in P:
        r = raw(q["src"], q["key"])
        check(q, r["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        p = {"id": q["id"], "pref": PREF, "muni": q["muni"], "place": q["place"], "geo_q": PREF + q["muni"] + place, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q.get("structure", "木造"), "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": "",
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認" if "災害" not in q["land_note"] else "土砂災害の区域に入っている（元の掲載による）",
             "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        ph = {"images": q["imgs"], "credit": "写真：" + credit[q["src"]] + "の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("tottori", len(P))


if __name__ == "__main__":
    main()
