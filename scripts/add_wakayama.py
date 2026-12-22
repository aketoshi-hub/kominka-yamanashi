"""和歌山県の古民家を足す（12/22 の毎日2県）。
県の「わかやま住まいポータルサイト」（わかやまLIFE、県と市町村の空き家バンク物件をまとめた県のサイト）から、
「公開中」の県・市町村空き家バンク物件のうち、建築年が1950年以前の木造の家。
値は data/raw/banks/wk_det.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
  python3 scripts/add_wakayama.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks" / "wk_det.json"
C = "2026-12-22"
Z = lambda s: unicodedata.normalize("NFKC", s)
WK = "和歌山県"
OFFICE = "わかやま住まいポータルサイト（わかやま移住定住支援センター）"
TEL = "073-422-6110"
LIST = "https://www.wakayamagurashi.jp/house/search/"
# 物件写真（album）の何番目が間取りか（preview_imgs で確かめた）
PLAN = {1759: 2}


def w(n, **k):
    k.update(pref=WK, n=n, id=f"wakayama-{n}")
    return k


P = [
 w(2097, muni="白浜町", place="玉伝", no="A-1739", deal="売買", price=100, price_text="100万円", built="1946年（昭和21年）", year=1946, fa=80.99, la=428.03, cond=2,
   cnote="掲載に傷みの記載なし。汲み取りトイレと灯油風呂で、水回りは手を入れる前提", structure="木造平屋建", rooms="5LDK以上", util="簡易水道、プロパンガス、汲み取り（洋）、灯油風呂",
   annex="駐車場、庭、農地", access="JR紀伊日置駅まで17km、小中学校12km", land_note="家のすぐ裏の畑は今は使われていて、ゆくゆく譲りたいとのこと",
   must=["A-1739", "100万円", "1946年", "80.99", "428.03"], setting="village", snote="白浜町の山あい、日置川沿いの玉伝。駅まで17km",
   feats=["昭和21年の平屋", "100万円", "裏に畑"],
   eye="山を背にした平屋で、和室がいくつも並ぶ大きな間取り。100万円なので、予算はほぼ改修に回せる。町まで遠いので、車と冬の暮らしを先に考えておくこと。"),
 w(2092, muni="かつらぎ町", place="笠田中", no="A-1733（29）", deal="売買", price=1980, price_text="1,980万円", built="1927年（昭和2年）", year=1927, fa=279.32, la=527.85, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り、下水道なし", structure="木造2階建", rooms="5LDK以上（1階和室4、2階和室2）", util="上水道、プロパンガス、汲み取り（洋）、電気風呂",
   annex="駐車場、庭、畑168㎡、宅地164.62㎡、別の畑1,059㎡（利用中）", access="JR笠田駅まで1.9km", land_note="畑と宅地が別につく",
   must=["A-1733", "1980万円", "1927年", "279.32", "527.85"], setting="town", snote="紀の川沿いの笠田。駅まで2km弱",
   feats=["昭和2年の大きな町家", "延床279㎡", "かまどの土間"],
   eye="通りに面して格子の並ぶ、昭和2年の大きな家。土間にはレンガのかまどが残る。延床279㎡、畑と宅地が別につく。値段は和歌山の古民家の中では高いほうなので、畑と別宅地を含めた全体の値打ちで考えること。"),
 w(2042, muni="新宮市", place="熊野川町赤木", no="A-1699", deal="売買", price=470, price_text="470万円", built="1950年（昭和25年）", year=1950, fa=139.12, la=513.86, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り（和）", structure="木造平屋建", rooms="4LDK（和室2、洋室2）", util="簡易水道、プロパンガス、汲み取り（和）、灯油風呂",
   annex="駐車場、庭、農地、付属屋2棟", access="JR新宮駅まで22.8km、小学校6.2km", land_note="",
   must=["A-1699", "470万円", "1950年", "139.12", "513.86"], setting="village", snote="熊野川沿いの山の集落、赤木",
   feats=["昭和25年の平屋", "庭と石垣の高台", "付属屋つき"],
   eye="石垣の上の平屋で、板の間の座敷から庭と山が見える。付属屋が2棟つく。熊野本宮と新宮の間の山あいで、店までは20km以上ある。"),
 w(2022, muni="北山村", place="大沼", no="A-1686", deal="売買", price=180, price_text="180万円", built="1894年（明治27年）", year=1894, fa=79.33, la=612.31, cond=2,
   cnote="60年前に改築（掲載による）。トイレは浄化槽で水洗", structure="木造平屋建", rooms="4K（和室4）", util="簡易水道、浄化槽、水洗（洋）、プロパンガス、灯油風呂",
   annex="庭、物置。駐車場なし", access="JR熊野市駅まで24.5km、保育園0.6km、小中学校2.2km", land_note="",
   must=["A-1686", "180万円", "1894年", "79.33", "612.31", "60年前に改築"], setting="village", snote="和歌山の飛び地、北山村の大沼。北山川沿い",
   feats=["明治27年の平屋", "飛び地の村", "180万円"],
   eye="明治27年の家を60年前に改築した平屋で、和室4間が田の字に並ぶ。水回りは別棟で、トイレは水洗。駐車場がないので、車をどこに置くかを村に聞くこと。全国でただ一つの飛び地の村で、筏下りの北山川がすぐそば。"),
 w(1996, muni="海南市", place="船尾", no="A-1670（R05-02）", deal="売買", price=500, price_text="500万円", built="1932年（昭和7年）", year=1932, fa=150.73, la=163.25, cond=2,
   cnote="掲載に傷みの記載なし。価格交渉可。トイレは汲み取り", structure="木造2階建", rooms="5LDK以上（1階和室1洋室1、2階和室4）", util="上水道、都市ガス、汲み取り（洋）、灯油風呂",
   annex="庭、未登記の木造倉庫12.39㎡。駐車場なし", access="JR海南駅まで2.0km、小学校0.2km", land_note="価格交渉可能。未登記の倉庫あり",
   must=["A-1670", "500万円", "1932年", "150.73", "163.25", "価格交渉可能"], setting="town", snote="紀州漆器の町、黒江に近い船尾の町並み",
   feats=["昭和7年の町家", "漆器の町並み", "中庭"],
   eye="紀州漆器の産地の町並みに建つ昭和7年の町家。中庭をはさんで奥に水回りがある。2階は和室4間。駅まで2km、小学校は200m。駐車場がないので、近くで借りる前提で考えること。"),
 w(1974, muni="田辺市", place="本宮町伏拝", no="A-1648", deal="売買", price=600, price_text="600万円", built="1947年（昭和22年）", year=1947, fa=138.82, la=378.37, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り", structure="木造2階建", rooms="5K（1階和室2洋室1、2階和室2）", util="上水道、プロパンガス、汲み取り（洋）、灯油風呂",
   annex="駐車場、庭、山林18,262㎡、農地4,708㎡", access="スーパー1.3km、小学校1.8km", land_note="山林18,262㎡と農地4,708㎡がつく",
   must=["A-1648", "600万円", "1947年", "138.82", "378.37", "18262"], setting="village", snote="熊野古道 中辺路の伏拝。本宮大社の手前の集落",
   feats=["昭和22年の2階建て", "山林1.8ha・農地0.5haつき", "熊野古道の集落"],
   eye="熊野古道の伏拝王子がある集落の家で、山林1.8haと農地0.5haがまとめてつく。家は昭和22年の2階建て。山と畑の手入れまで含めて暮らす人向け。山林の境界は買う前に現地で確かめること。"),
 w(1961, muni="海南市", place="阪井", no="A-1636（R04-12）", deal="売買", price=500, price_text="500万円", built="1921年（大正10年）", year=1921, fa=114.8, la=154.81, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り", structure="木造2階建", rooms="1階和室3、2階洋室1", util="上水道、汲み取り（洋）、電気風呂",
   annex="", access="JR海南駅まで5.1km、保育園1.1km、小中学校1.3km", land_note="",
   must=["A-1636", "500万円", "1921年", "114.8", "154.81"], setting="town", snote="海南市阪井。バス停、スーパー、学校が近い",
   feats=["大正10年の通り土間の家", "土間が広い", "学校とスーパーが近い"],
   eye="大正10年の家で、真ん中を通り土間が抜け、両側に和室が並ぶ。土間が広いので、店や作業場にもしやすい。バス停、スーパー、学校が近い。"),
 w(1941, muni="田辺市", place="本宮町本宮", no="A-1621", deal="売買", price=600, price_text="600万円", built="1926年（大正15年）", year=1926, fa=93.37, la=672.83, cond=2,
   cnote="掲載に傷みの記載なし。値段交渉可能。トイレは汲み取り（和）", structure="木造平屋建（離れ2階建）", rooms="母屋 和室6、離れ 板間2", util="上水道、プロパンガス、汲み取り（和）、灯油風呂",
   annex="庭、2階建ての離れ。駐車場なし（近くで借りる必要あり）", access="小中学校0.8km、スーパー3.9km", land_note="値段交渉可能。駐車場は近隣で借りる",
   must=["A-1621", "600万円", "1926年", "93.37", "672.83", "値段交渉可能"], setting="town", snote="熊野本宮大社のある本宮",
   feats=["大正15年の平屋", "離れつき", "本宮大社の町"],
   eye="熊野本宮大社の町にある大正15年の平屋で、2階建ての離れがつく。敷地は672㎡。駐車場がないので、近くで借りる必要がある。"),
 w(1922, muni="印南町", place="印南", no="A-1602（78）", deal="売買・賃貸", price=200, price_text="売買200万円／賃貸 月2.5万円", built="1950年（昭和25年）", year=1950, fa=74.37, la=88.63, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り", structure="木造2階建", rooms="5LDK以上（1階和室1洋室1、2階和室4）", util="上水道、プロパンガス、汲み取り（洋）、灯油風呂",
   annex="駐車場なし。ペット可", access="JR印南駅まで0.85km、小学校0.5km、スーパー1km", land_note="",
   must=["A-1602", "200万円", "2.5万円", "1950年", "74.37", "88.63"], setting="town", snote="印南の港町。駅まで歩ける",
   feats=["昭和25年の2階建て", "買っても借りてもよい", "駅まで850m"],
   eye="印南の港町の2階建てで、買うなら200万円、借りるなら月2.5万円。駅まで歩けて、ペットも可。敷地が88㎡と小さいので、駐車場は別に探すこと。"),
 w(1863, muni="すさみ町", place="江住", no="A-1554", deal="賃貸", price=None, price_text="月3万円（賃貸）", built="1940年（昭和15年）", year=1940, fa=105.95, la=None, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り（和）", structure="木造平屋建", rooms="5DK（和室5）", util="上水道、浄化槽、プロパンガス、汲み取り（和）、電気風呂",
   annex="庭、離れた場所に農地437㎡。駐車場なし。ペット不可", access="JR江住駅まで0.5km、コンビニ1km", land_note="家と離れた場所に農地がある",
   must=["A-1554", "3万円", "1940年", "105.95"], setting="village", snote="すさみ町江住。海と駅のそば",
   feats=["昭和15年の平屋", "月3万円で借りられる", "駅まで500m"],
   eye="昭和15年の平屋を月3万円で借りられる。和室5間で、駅まで500m、海もすぐ。農地437㎡が別の場所につく。借りる家なので、手を入れる範囲は先に貸主と決めること。"),
 w(1759, muni="太地町", place="太地", no="A-1478", deal="売買", price=300, price_text="300万円", built="1915年（大正4年）", year=1915, fa=100.9, la=102.55, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り", structure="木造2階建", rooms="5LDK以上（1階和室3洋室1、2階和室3洋室1）", util="上水道、プロパンガス、汲み取り（洋）、ガス風呂",
   annex="庭。駐車場なし", access="JR太地駅まで2.6km、小学校0.4km、スーパー0.4km", land_note="",
   must=["A-1478", "300万円", "1915年", "100.9", "102.55"], setting="town", snote="捕鯨の町、太地の路地",
   feats=["大正4年の2階建て", "小学校とスーパーまで400m", "300万円"],
   eye="大正4年の2階建てで、和室が上下に3間ずつ。古い町の路地の中なので、車は近くに置き場を探すこと。"),
 w(1687, muni="日高川町", place="下田原", no="A-1422", deal="売買", price=200, price_text="200万円", built="1911年（明治44年）", year=1911, fa=114.43, la=480.28, cond=2,
   cnote="掲載に傷みの記載なし。トイレは汲み取り（洋）", structure="木造平屋建（屋根裏あり）", rooms="4K（母屋 和室3＋屋根裏和室1、別棟に和室2と風呂・トイレ）", util="上水道、プロパンガス、汲み取り（洋）、ガス風呂",
   annex="別棟2棟、広い倉庫、駐車場、庭", access="JR御坊駅まで20.8km、小学校5.5km", land_note="",
   must=["A-1422", "200万円", "1911年", "114.43", "480.28", "趣ある古民家"], setting="village", snote="日高川の中流、下田原",
   feats=["明治44年の古民家", "広い倉庫と別棟2棟", "200万円"],
   eye="町が「趣ある古民家」と書く明治44年の家。母屋に土間と台所が通り、別棟が2棟と広い倉庫がつく。倉庫は作業場や車庫に使える。御坊の町まで20km。"),
 w(1680, muni="日高川町", place="上初湯川", no="A-1418", deal="売買", price=10, price_text="10万円", built="1926年（大正15年）", year=1926, fa=73.54, la=996.65, cond=3,
   cnote="水は谷水、トイレは汲み取り（和）。直して住む前提", structure="木造平屋建", rooms="4K（板間4）", util="谷水、汲み取り（和）、灯油風呂",
   annex="農地250㎡。駐車場なし", access="JR藤並駅まで31.2km、コミュニティタクシー「岡田」停まで徒歩2分", land_note="農地を含むので農地法3条の申請が要る",
   must=["A-1418", "10万円", "1926年", "73.54", "996.65", "農地法3条"], setting="woods", snote="日高川上流の山の集落、上初湯川。眺めがよい",
   feats=["大正15年の平屋", "10万円", "谷水の暮らし"],
   eye="10万円の大正15年の平屋で、土間と板間の古い造りが残る。水は谷水。農地がついているので、農地法3条の申請が要る。眺めはよいが町まで30km以上あるので、山で暮らす覚悟のある人向け。"),
 w(1669, muni="橋本市", place="高野口町大野", no="A-1406（№120）", deal="売買", price=1600, price_text="1,600万円", built="1935年（昭和10年）10月頃", year=1935, fa=150.71, la=871.06, cond=2,
   cnote="現況引き渡し、売主は修繕費を負担しない。金額交渉に応じる。トイレは汲み取り", structure="木造（登記は平屋、実際は2階あり）", rooms="母屋 和室5・応接室1、2階建ての離れ 和室3、旧工場",
   util="上水道、プロパンガス、汲み取り（洋）、灯油風呂", annex="2階建ての離れ、旧工場、駐車場、庭、農地。ペット可", access="JR高野口駅まで0.8km、京奈和道のインターが近い",
   land_note="現況引き渡し。引き渡し後の売主責任は免除する特約。賃貸ならDIY可",
   must=["A-1406", "1600万円", "1935年", "150.71", "871.06"], setting="town", snote="高野口の町。駅まで800m",
   feats=["昭和10年の屋敷", "離れと旧工場つき", "敷地871㎡"],
   eye="昭和10年ごろの屋敷で、母屋に離れと旧工場がつき、敷地は871㎡ある。駅まで800m、インターも近い。現況のままの引き渡しで売主は修繕しないので、建物の状態は専門家と見てから値段の交渉をすること。"),
 w(1608, muni="日高川町", place="船津", no="A-1356", deal="賃貸", price=None, price_text="月2.5万円（賃貸）", built="1901年（明治34年）", year=1901, fa=71.9, la=400.76, cond=3,
   cnote="建物の一部に白アリ被害あり（掲載による）", structure="木造平屋建", rooms="4DK（和室4）", util="上水道、浄化槽、水洗（洋）、プロパンガス、灯油風呂",
   annex="駐車場、庭。ペットは屋外のみ", access="JR御坊駅まで14.3km、小学校0.7km、道の駅が近い", land_note="手入れのできる人を希望。日曜大工で直せる人が向く（掲載による）",
   must=["A-1356", "2.5万円", "1901年", "71.9", "400.76", "白アリ被害"], setting="village", snote="日高川沿い、県道26号沿いの船津",
   feats=["明治34年の平屋", "月2.5万円", "道の駅が近い"],
   eye="明治34年の平屋を月2.5万円で借りられる。白アリの被害が一部にあると書かれていて、貸主は自分で直せる人を望んでいる。借りて直す前提なので、どこまで手を入れてよいかを最初に書面で決めること。"),
]


def raw():
    d = json.loads(RAW.read_text(encoding="utf-8"))
    return {int(r["url"].rstrip("/").rsplit("/", 1)[1]): r for r in d["details"]}


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    for k in ("fa", "la"):
        if q.get(k):
            assert f'{q[k]:g}' in bz, (q["id"], k)


def imgs(q, r):
    urls = list(dict.fromkeys(u for u in r.get("imgs", []) if f"/property/album/{q['n']}/" in u))
    pi = PLAN.get(q["n"], 1)
    out = [{"url": u, "caption": ""} for i, u in enumerate(urls) if i != pi]
    out.append({"url": urls[pi], "caption": "間取り図（元の掲載）", "plan": True})
    return out


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    R = raw()
    for q in P:
        r = R[q["n"]]
        check(q, r["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        p = {"id": q["id"], "pref": WK, "muni": q["muni"], "place": q["place"], "geo_q": WK + q["muni"] + place, "src": "wk_pref", "src_no": "物件ID " + q["no"],
             "url": r["url"], "office": OFFICE, "tel": TEL, "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        ph = {"images": imgs(q, r), "credit": "写真：わかやま住まいポータルサイト（和歌山県）の物件ページ", "credit_url": r["url"], "geo_q": p["geo_q"]}
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wakayama", len(P))


if __name__ == "__main__":
    main()
