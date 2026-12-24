"""香川県の古民家を足す（12/24 の毎日2県）。
県の空き家ポータル（akiya.pref.kagawa.lg.jp）は Actions から開けないので、市町の空き家バンクをたどった。
戦前の家がまとまって出ていたのは小豆島町の空き家バンク（町の移住・定住支援サイト）。交渉中・改修中の物件は外した。
土庄町は物件資料PDFを全部見たが、ほとんどが昭和30年以降。善通寺市・琴平町は物件一覧が読めなかった。
値は data/raw/banks/kg_shodo.json の本文から手で写し、check() で確かめる。写真の順は data/raw/preview/kg_shodo.txt から取る（最後の1枚が間取り図）。
  python3 scripts/add_kagawa.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PRE = ROOT / "data" / "raw" / "preview"
C = "2026-12-24"
Z = lambda s: unicodedata.normalize("NFKC", s)
PREF = "香川県"
SD = dict(muni="小豆島町", src="kg_shodo", bank="kg_shodo", office="小豆島町役場（小豆島町空き家バンク）", tel="0879-82-7011")
CITY_IN = "都市計画区域内（建ぺい率70%・容積率200%）"

P = [
 dict(SD, id="kagawa-shodoshima-405", key="264", place="岩谷", no="物件No.405", deal="賃貸", price=None, price_text="月4万5千円（賃貸）", built="1886年（明治19年、昭和55年増築）", year=1886,
      fa=183.39, la=418.74, cond=1, cnote="畳の一部に沈みがあるが、室内の状態はよい（掲載による）", structure="木造瓦葺き平屋建て", rooms="5K以上",
      util="上水道、水洗トイレ、プロパンガス", annex="駐車場なし（近くに1台分を借りている）", access="岩ケ谷バス停から歩いて3分",
      land_note="都市計画区域外。現状のままの取引", must=["405", "45000円", "明治19年", "418.74", "183.39"],
      setting="village", snote="小豆島町岩谷。坂を下ると海が見渡せる", feats=["明治19年の平屋", "海の見える坂の上", "部屋数が多い"],
      eye="明治19年の平屋で、ゆるい坂を上がった先にある。坂を下れば海が広がる。部屋数が多く、室内の状態はよい。月4万5千円で借りられる。車は近くに1台分借りる形。"),
 dict(SD, id="kagawa-shodoshima-408", key="246", place="馬木", no="物件No.408", deal="賃貸", price=None, price_text="月5万円（賃貸）", built="1868年（明治元年）", year=1868,
      fa=99.90, la=314.42, cond=1, cnote="室内の状態はよい。白蟻の予防をしてある（掲載による）", structure="木造瓦葺平屋建て", rooms="4LDK",
      util="上水道、水洗トイレ、オール電化（IH）", annex="駐車場なし（近くに有料駐車場）。物置は所有者が使う", access="馬木バス停から歩いて2分",
      land_note="家財道具や家電は使ってよい。ペット不可。間取り図の「空き家バンク登録外建物」は所有者の物置（掲載による）", must=["408", "50000円", "明治元年", "314.42", "99.90"],
      setting="village", snote="小豆島町馬木。醤油蔵の並ぶ地区の近く", feats=["明治元年の平屋", "オール電化で水回りは新しい", "家財つきですぐ住める"],
      eye="明治元年の平屋だが、水回りは直してあり、オール電化。家財や家電もそのまま使える。島で暮らしを試すのに向く。月5万円。車は近くの有料駐車場を借りる。"),
 dict(SD, id="kagawa-shodoshima-547", key="229", place="安田", no="物件No.547", deal="賃貸", price=None, price_text="月3万円（賃貸）", built="1926年（大正15年）", year=1926,
      fa=84.16, la=203.66, cond=2, cnote="畳の一部に沈みがある（掲載による）", structure="木造瓦葺平屋建て", rooms="5K以上",
      util="上水道、汲み取りトイレ、プロパンガス", annex="シャッターつき物置（軽自動車1台の駐車に使える）", access="安田上バス停から歩いて5分",
      land_note="ペット可（室内も）。" + CITY_IN, must=["547", "30000円", "大正15年", "203.66", "84.16"],
      setting="town", snote="小豆島町安田。スーパーや銀行が近い", feats=["大正15年の平屋", "月3万円", "ペット可"],
      eye="大正15年の平屋が月3万円。スーパーも銀行も近く、小学校まで350m。ペットを室内で飼える。トイレは汲み取りなので、気になるなら所有者に相談すること。"),
 dict(SD, id="kagawa-shodoshima-563", key="251", place="室生", no="物件No.563", deal="売買", price=380, price_text="380万円", built="1928年（昭和3年）", year=1928,
      fa=79.33, la=383.05, cond=3, cnote="雨漏りで土壁の剥落や畳の傷みがあり、屋根瓦の落下、外壁の穴、基礎の延石の崩れもある。大規模な修繕が要る（掲載による）", structure="木造瓦葺平屋建て", rooms="5K以上",
      util="上水道、水洗トイレ、プロパンガス", annex="納屋、中庭", access="室生バス停から歩いて4分",
      land_note="都市計画区域外。残っている家財は、買い手が決まれば所有者が処分する（掲載による）", must=["563", "380万円", "昭和3年", "383.05", "79.33"],
      setting="village", snote="小豆島町室生。海の目の前", feats=["海の目の前", "母屋と納屋に囲まれた中庭", "昭和3年の平屋"],
      eye="海の目の前に建つ昭和3年の平屋。母屋と納屋で中庭を囲む造りで、外から見えにくく静か。ただ傷みは大きく、屋根も壁も基礎も直す前提。修繕費を見込んで考えること。"),
 dict(SD, id="kagawa-shodoshima-560", key="248", place="蒲野", no="物件No.560", deal="売買", price=1250, price_text="1,250万円", built="1923年（大正12年、昭和42年）", year=1923,
      fa=210.56, la=675.72, cond=1, cnote="いまは所有者が住んでいて、引き渡し後すぐ住める。離れの畳に傷み、母屋と離れに雨漏り跡が1か所ずつ（掲載による）", structure="木造瓦葺平屋建て", rooms="5K以上",
      util="上水道、水洗トイレ、プロパンガス", annex="離れ、元店舗の軽量鉄骨の建物、駐車場、更地", access="蒲野バス停から歩いて6分",
      land_note="都市計画区域外。家電などの残置物は相談（掲載による）", must=["560", "1250万円", "大正12年", "675.72", "210.56"],
      setting="field", snote="小豆島町蒲野。田畑の広がる島の南東", feats=["大正12年の母屋と離れ", "元店舗の建物つき", "民泊や別荘にも"],
      eye="大正12年の母屋に、離れと元店舗の建物がつく。敷地は675㎡で、横の更地は駐車場やバーベキューに使える。いまも人が住んでいて、すぐ入れる状態。民泊や別荘を考える人向け。"),
 dict(SD, id="kagawa-shodoshima-228", key="221", place="安田", no="物件No.228", deal="売買", price=380, price_text="380万円", built="1896年（明治29年、昭和44年）", year=1896,
      fa=158.14, la=505.68, cond=2, cnote="古い方の建物の室内に白蟻の跡と床の沈みがある（掲載による）", structure="木造瓦葺平屋建て", rooms="5K以上",
      util="上水道、水洗トイレ、プロパンガス", annex="駐車場、中庭", access="安田上バス停から歩いて6分",
      land_note="現状のままの取引。" + CITY_IN, must=["228", "380万円", "明治29年", "505.68", "158.14"],
      setting="town", snote="小豆島町安田。病院やスーパー、学校が近い", feats=["明治29年の家", "L字の建物と日当たりのよい中庭", "町なかで暮らしやすい"],
      eye="明治29年の建物と昭和44年の建物がL字につながり、日当たりのよい中庭を囲む。病院もスーパーも学校も近い。古い方には白蟻の跡と床の沈みがあるので、床下を見てから決めること。"),
 dict(SD, id="kagawa-shodoshima-518", key="184", place="安田", no="物件No.518", deal="賃貸", price=None, price_text="月4万円（賃貸、敷金2か月・礼金1か月）", built="1945年（昭和20年）", year=1945,
      fa=42.64, la=59.50, cond=1, cnote="令和8年2月に内装や畳をリフォーム済みで、すぐ住める（掲載による）", structure="木造瓦葺平屋建て", rooms="2K",
      util="上水道、水洗トイレ、プロパンガス", annex="駐車1台", access="安田上バス停から歩いて9分",
      land_note="ペット不可・喫煙不可。" + CITY_IN, must=["518", "40000円", "昭和20年", "59.50", "42.64"],
      setting="town", snote="小豆島町安田の静かな場所", feats=["昭和20年の小さな平屋", "内装リフォーム済み", "一人暮らし向け"],
      eye="昭和20年の小さな平屋で、令和8年に内装と畳を新しくしてある。2Kで一人暮らしにちょうどいい。月4万円で、敷金と礼金がかかる。ペットとたばこは不可。"),
 dict(SD, id="kagawa-shodoshima-510", key="172", place="草壁本町", no="物件No.510", deal="売買", price=150, price_text="150万円", built="1926年（大正15年）", year=1926,
      fa=91.73, la=190.91, cond=2, cnote="母屋に雨漏り跡や大きな床の沈みはない。風呂・給湯器・洗面台は修繕が要る。離れは雨漏りがあり屋根と天井の修繕が要る（掲載による）", structure="木造瓦葺平屋建て", rooms="4DK",
      util="上水道、汲み取りトイレ、プロパンガス", annex="離れ。駐車場なし（近くに月極駐車場）", access="草壁本町バス停から歩いて2分",
      land_note="現状のままの取引。残置物あり。" + CITY_IN, must=["510", "150万円", "大正15年", "190.91", "91.73", "古民家"],
      setting="town", snote="小豆島町草壁本町。小学校まで180m", feats=["大正15年の古民家", "150万円", "学校や店が近い"],
      eye="大正15年の古民家で、少しずつ手を入れながら使われてきた。母屋に大きな傷みはなく、150万円。風呂と給湯器は直す必要があり、離れは雨漏りがある。小学校まで180mで、子育てに向く場所。"),
 dict(SD, id="kagawa-shodoshima-163", key="82", place="福田", no="物件No.163", deal="賃貸", price=None, price_text="月5万円（賃貸、要相談）", built="1916年（大正5年）", year=1916,
      fa=141.51, la=313.79, cond=3, cnote="要改修（掲載による）", structure="木造瓦葺二階建て", rooms="5K以上",
      util="上水道、水洗トイレ、プロパンガス", annex="駐車場、中庭", access="福田港バス停から歩いて10分",
      land_note="都市計画区域外。内覧は所有者が対応。現状のままの取引", must=["163", "50000円", "大正5年", "313.79", "141.51"],
      setting="village", snote="小豆島町福田。葦田八幡神社と福武ハウスのすぐ近く", feats=["大正5年の2階建て", "中庭のある家", "福田港まで歩いて10分"],
      eye="大正5年の2階建てで、中庭がある。葦田八幡神社とアートの拠点の福武ハウスがすぐそばで、福田港まで歩いて10分。要改修の家を月5万円で借りる形なので、どこまで直してよいか所有者と話して決めること。"),
]

CREDIT = {"kg_shodo": "小豆島町空き家バンク"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        if re.search(r"/detail/" + key + r"(\?|$)", r["url"]):
            return r
    raise KeyError(key)


def pre(bank, pkey):
    out = []
    for ln in (PRE / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey:
            out.append((int(a[1]), a[-1]))
    return out


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    head = body[body.find("物件No"):][:60]
    assert not re.search("交渉中|改修中|成約|契約", head), (q["id"], head)


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q["bank"]), q["key"])
        check(q, r["body"])
        url = r["url"]
        p = {"id": q["id"], "pref": PREF, "muni": q["muni"], "place": q["place"], "geo_q": PREF + "小豆郡" + q["muni"] + q["place"], "src": q["src"], "src_no": q["no"],
             "url": url, "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        rows = pre(q["bank"], q["key"])
        last = max(i for i, _ in rows)
        imgs, plans = [], []
        for i, u in rows:
            if i == last:
                plans.append({"url": u, "caption": "間取り図（元の掲載）", "plan": True})
            else:
                imgs.append({"url": u, "caption": ""})
        phs["props"][p["id"]] = {"images": imgs + plans, "credit": "写真：" + CREDIT[q["src"]] + "の物件ページ", "credit_url": url, "geo_q": p["geo_q"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("kagawa", len(P))


if __name__ == "__main__":
    main()
