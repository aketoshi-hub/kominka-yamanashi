"""山口県の古民家を足す（12/23 の毎日2県）。
県の移住サイト「住んでみぃね！ぶちええ山口」の空き家バンク一覧から市町のバンクをたどり、
長門市（ながと暮らし、商談中を除いた古い順の一覧）と下関市（下関市空き家バンクナビ）の戦前の家を選んだ。
値は data/raw/banks/yg_*.json の本文から手で写し、check() で確かめる。写真の順は data/raw/preview/yg_*.txt から取る。
  python3 scripts/add_yamaguchi.py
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
C = "2026-12-23"
Z = lambda s: unicodedata.normalize("NFKC", s)
PREF = "山口県"
NG = dict(muni="長門市", src="yg_nagato", bank="yg_nagato", office="長門市定住支援（長門市空き家情報バンク）", tel="0837-27-0091")
SM = dict(muni="下関市", src="yg_shimo", bank="yg_shimo", office="下関市空き家バンクナビ（下関市役所）", tel="083-231-1111")

P = [
 dict(NG, id="yamaguchi-nagato-519", key="/akiya/519", place="仙崎", no="No.519", price=50, price_text="50万円（土地建物、応相談）", built="1882年（明治15年、昭和50年増築）", year=1882,
      fa=230.94, la=376.33, cond=3, cnote="床のたわみと雨漏りがある。現状のまま引き渡し（掲載による）", structure="木造瓦葺2階建", rooms="6K以上",
      util="上水道、下水道、水洗トイレ", annex="駐車場なし（近くに月極駐車場）", access="仙崎駅から約1.5km、市役所まで約0.5km",
      land_note="家財の処分は所有者が負う。登記・名義の関係で取得まで時間がかかることがある", must=["No.519", "50万円", "明治15年", "376.33", "230.94"],
      setting="town", snote="長門市仙崎。漁港の町で、歩いて海へ出られる", feats=["明治15年の2階建て", "部屋数が多い", "50万円"],
      eye="明治15年の2階建てで、230㎡と広く部屋が多い。仙崎の港町にあり、海まで歩ける。床のたわみと雨漏りがあるので、直す費用を見込んで考えること。登記の整理に時間がかかることがある。"),
 dict(NG, id="yamaguchi-nagato-304", key="/akiya/304", place="東深川", no="No.304", price=200, price_text="200万円（土地建物）", built="1904年（明治37年）", year=1904,
      fa=184.98, la=411.15, cond=2, cnote="天井と床のたわみがある。天井と屋根は平成28年に直してある（掲載による）", structure="木造瓦葺平屋建", rooms="6K以上",
      util="上水道、下水道、水洗トイレ", annex="駐車場（入口の幅2.2m）", access="長門市の中心、東深川",
      land_note="駐車場の入口はブロック塀を取れば広げられる", must=["No.304", "200万円", "明治37年", "411.15", "184.98"],
      setting="town", snote="長門市東深川。市の中心部で買い物に便利", feats=["明治37年の平屋の古民家", "屋根は直してある", "町なかで便利"],
      eye="明治37年の平屋の古民家で、屋根と天井は平成28年に直してある。市の中心にあって暮らしやすい。床と天井のたわみは残るので、内覧で傷み具合を確かめること。"),
 dict(NG, id="yamaguchi-nagato-502", key="/akiya/502", place="仙崎", no="No.502", price=180, price_text="180万円（土地建物、応相談）", built="1914年（大正3年）", year=1914,
      fa=82.93, la=126.49, cond=1, cnote="屋根と外壁は直してある（掲載による）", structure="木造瓦葺平家建", rooms="4K",
      util="上水道、下水道、水洗トイレ", annex="駐車場なし（近くに有料駐車場）", access="仙崎の港町。海の近く",
      land_note="家財は所有者が処分する。要るなら譲ってもらえる", must=["No.502", "180万円", "大正3年", "126.49", "82.93"],
      setting="town", snote="長門市仙崎の路地", feats=["大正3年の平屋", "屋根と外壁は修繕済み", "海の近く"],
      eye="大正3年の小さな平屋で、屋根と外壁はもう直してある。海の近くの路地にあり、一人や二人で住むのにちょうどいい広さ。車は近くの有料駐車場を借りる。"),
 dict(NG, id="yamaguchi-nagato-459", key="/akiya/459", place="仙崎", no="No.459", price=50, price_text="50万円（土地建物、応相談）", built="1914年（大正3年）", year=1914,
      fa=73.02, la=95.39, cond=3, cnote="床のたわみが何か所かある。現状のまま引き渡し（掲載による）", structure="木造瓦葺2階建", rooms="4K",
      util="上水道、下水道、水洗トイレ", annex="敷地に車は入れない", access="仙崎の港町",
      land_note="家財の処分費用は買う人が負う", must=["No.459", "50万円", "大正3年", "95.39", "73.02"],
      setting="town", snote="長門市仙崎の町なか", feats=["大正3年の2階建て", "50万円", "港町の町家"],
      eye="大正3年の小さな2階建てが50万円。港町の町なかにある。床のたわみがあり、家財の片付けも買う側なので、その費用を足して考えること。車は敷地に入らない。"),
 dict(NG, id="yamaguchi-nagato-461", key="/akiya/461", place="三隅下", no="No.461", price=50, price_text="50万円（土地建物、応相談）", built="1919年（大正8年）", year=1919,
      fa=156.73, la=553.76, cond=3, cnote="たわみと雨漏りがあり、一部壊れている。現状のまま引き渡し（掲載による）", structure="木造瓦葺平家建", rooms="6K以上",
      util="上水道、汲み取りトイレ（下水道は建物の近くまで来ている）", annex="附属家124.23㎡（明治37年、昭和19年増築）、畑446.80㎡、駐車2台", access="長門市三隅。田畑の広がる里",
      land_note="下水道は引き込めば使える。登記・名義の関係で取得まで時間がかかることがある", must=["No.461", "50万円", "大正8年", "553.76", "156.73"],
      setting="village", snote="長門市三隅下の里", feats=["大正8年の平屋", "明治の附属家と畑つき", "50万円"],
      eye="大正8年の平屋に、明治37年の附属家と畑がつく。敷地は550㎡あり、50万円。雨漏りと壊れた所があるので、直すつもりで見に行くこと。下水道は引き込めば使える。"),
 dict(NG, id="yamaguchi-nagato-513", key="/akiya/513", place="油谷河原", no="No.513", price=200, price_text="200万円（土地建物、応相談）", built="1934年（昭和9年、昭和46〜54年に増築）", year=1934,
      fa=194.74, la=294.23, cond=2, cnote="床のたわみと雨漏りの跡がある。現状のまま引き渡し（掲載による）", structure="木造瓦・亜鉛メッキ鋼板葺2階建", rooms="6K以上",
      util="下水道、水洗トイレ（上水道はなし）", annex="物置19.20㎡、山林1,955㎡、家庭菜園のできる場所、駐車場", access="油谷の集落。出かけやすい場所",
      land_note="家財の処分は売主と買主で相談して決める", must=["No.513", "200万円", "昭和9年", "294.23", "194.74"],
      setting="village", snote="長門市油谷河原", feats=["昭和9年の2階建て", "山林と菜園つき", "部屋数が多い"],
      eye="昭和9年の2階建てで、何度か増築して190㎡ある。山林と菜園の場所がつく。上水道はないので、水をどこから取るのかを先に確かめること。"),
 dict(NG, id="yamaguchi-nagato-488", key="/akiya/488", place="仙崎", no="No.488", price=80, price_text="80万円（土地建物、応相談）", built="1934年（昭和9年）", year=1934,
      fa=119.24, la=90.96, cond=2, cnote="床のたわみがある。現状のまま引き渡し（掲載による）", structure="木造瓦葺2階建、木造金属板葺平家建", rooms="4K",
      util="上水道、下水道、水洗トイレ", annex="駐車場なし。前の道は一方通行", access="仙崎の港町。海の近く",
      land_note="家財は所有者が処分する。要るなら譲ってもらえる。登記・名義の関係で取得まで時間がかかることがある", must=["No.488", "80万円", "昭和9年", "90.96", "119.24"],
      setting="town", snote="長門市仙崎の町なか", feats=["昭和9年の2階建て", "80万円", "海の近く"],
      eye="昭和9年の2階建てが80万円。港町の町なかで、海も店も近い。床のたわみはあるが、水回りは下水道につながっている。車は置けないので、近くの駐車場を探すこと。"),
 dict(SM, id="yamaguchi-shimonoseki-153", key="/257/", place="菊川町大字上保木", no="No.153", price=720, price_text="720万円（相談可）", built="明治中期ごろ（掲載による）", year=1890,
      fa=170.24, la=777.67, cond=2, cnote="", structure="木造平屋建て", rooms="和室6畳3・4畳1、板間2、台所板間、土間",
      util="", annex="駐車場2台、庭", access="込堂バス停から歩いて7分", land_note="市街化調整区域の建物は、売買や使い方の変更ができない場合がある。宅建業者か市の建築指導課へ確かめる",
      must=["No.153", "720万", "明治中期頃", "170.24", "777.67", "上保木"], setting="village", snote="下関市菊川町の田園。手入れされた庭がある",
      feats=["明治中期の古民家", "広い土間", "手入れされた庭"],
      eye="明治の中ごろの古民家で、広い土間と、石と植木の手入れされた庭がある。座敷は続き間で、集まりにも使える。市街化調整区域にあるので、店や宿にするなら先に市へ確かめること。"),
 dict(SM, id="yamaguchi-shimonoseki-232", key="/1635/", place="松屋本町1丁目", no="No.232", price=200, price_text="200万円", built="1911年（明治44年）", year=1911,
      fa=316.33, la=516, cond=2, cnote="", structure="木造2階建て", rooms="9DK", util="", annex="駐車場2台", access="小月駅から車で7分",
      land_note="市街化調整区域の建物は、売買や使い方の変更ができない場合がある。宅建業者か市の建築指導課へ確かめる",
      must=["No.232", "200万", "明治44年", "316.33", "516"], setting="village", snote="下関市小月の近く、松屋本町ののどかな場所",
      feats=["明治44年の大きな家", "9DKで316㎡", "200万円"],
      eye="明治44年の2階建てで、9DK・316㎡と大きい。200万円で、大家族や、人が集まる場所にも使える広さがある。元の掲載に間取り図はないので、内覧で部屋の並びを確かめること。"),
]

CREDIT = {"yg_nagato": "長門市空き家情報バンク（ながと暮らし）", "yg_shimo": "下関市空き家バンクナビ"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        if r["url"].endswith(key):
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


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q["bank"]), q["key"])
        check(q, r["body"])
        p = {"id": q["id"], "pref": PREF, "muni": q["muni"], "place": q["place"], "geo_q": PREF + q["muni"] + q["place"], "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": "売買", "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q["src"] == "yg_nagato":
            p["hazard"] = "長門市の掲載では土砂災害・津波のハザードマップとも区域外"
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        pk = q["key"].strip("/").split("/")[-1]
        rows = pre(q["bank"], pk)
        ph = {}
        if q["src"] == "yg_nagato":
            # 先頭9枚がこの物件の写真（10枚目からは他の物件の紹介）。間取り図は物件資料PDFの1ページ目
            imgs = [u for i, u in rows if i <= 8 and not u.endswith("#p")]
            pdf = [u.split("#")[0] for i, u in rows if u.endswith(".pdf#p")]
            assert len(imgs) == 9 and pdf, q["id"]
            ph["images"] = [{"url": u, "caption": ""} for u in imgs]
            ph.update(plan_pages=pdf[:1], plan_page_nums=[0])
        else:
            ph["images"] = [{"url": u, "caption": ""} for u in dict.fromkeys(u for i, u in rows)]
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の物件ページ", credit_url=r["url"], geo_q=p["geo_q"])
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("yamaguchi", len(P))


if __name__ == "__main__":
    main()
