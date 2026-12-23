"""島根県の古民家を足す（12/23 の毎日2県）。
県の移住サイト「くらしまねっと」の市町村空き家情報一覧から各町の空き家バンクをたどり、
受付中の戦前の家を選んだ（美郷町・川本町・奥出雲町）。
値は data/raw/banks/sm_*.json の本文から手で写し、check() で確かめる。写真の順は data/raw/preview/sm_*.txt（確認用の一覧）から取る。
  python3 scripts/add_shimane.py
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
PREF = "島根県"
MS = dict(muni="美郷町", src="sm_misato", bank="sm_misato", office="美郷町 活気あふれる町づくり課", tel="0855-75-1212")
KW = dict(muni="川本町", src="sm_kawamoto", bank="sm_kawamoto", office="かわもと暮らし情報センター（川本町空き家バンク）", tel="0855-74-2110")
OK = dict(muni="奥出雲町", src="sm_okumemo", bank="sm_okumemo", office="奥出雲町役場 奥出雲創生課", tel="0854-54-2514")

P = [
 dict(MS, id="shimane-misato-163", key="properties_post-712", pkey="properties_post_712", place="都賀行", no="No.163", deal="売買", price=250, price_text="250万円",
      built="1925年ごろ（大正14年頃）", year=1925, fa=None, la=None, cond=2, cnote="町の掲載では補修は不要。トイレは汲み取り（掲載による）", structure="木造2階建て",
      rooms="1階 和室8畳2・6畳2、DK、土間、倉庫／2階 和室8畳2", util="簡易水道、灯油風呂、汲み取りトイレ", annex="倉庫、車庫2台、田畑",
      access="美郷町の都賀行。江の川沿いの集落", land_note="土砂災害特別警戒区域に家屋の一部がかかる（掲載による）。面積は掲載なし",
      must=["No.163", "250万円", "大正14年頃", "都賀行", "受付中"], setting="village", snote="美郷町都賀行。山と田んぼに囲まれた集落",
      feats=["大正14年ごろの2階建て", "土間と倉庫つき", "田畑つき"],
      eye="大正の終わりに建った2階建てで、土間と倉庫が残る。町は補修いらずと書いていて、田畑もつく。家の一部が土砂災害特別警戒区域にかかるので、町と県の地図で場所を確かめてから決めること。",
      plan=None),
 dict(MS, id="shimane-misato-159", key="properties_post-880", pkey="properties_post_880", place="志君", no="No.159", deal="賃貸", price=None, price_text="月1万8千円（賃貸）",
      built="築130年経過（掲載による、1890年代）", year=1895, fa=None, la=None, cond=3, cnote="雨漏りあり。屋根・天井・温水器・外壁に補修が要る（掲載による）",
      structure="木造平屋建て", rooms="和室8畳2・6畳2、洋室8畳・5畳、DK8畳、パントリー", util="井戸水、電気風呂、汲み取りトイレ", annex="離れ、庭約170㎡、駐車場7台、田畑",
      access="美郷町の志君。井戸のある家", land_note="土砂災害特別警戒区域の区域内（掲載による）。離れ・洋室・台所は改築済み",
      must=["No.159", "18000円", "築130年", "志君", "受付中"], setting="village", snote="美郷町志君の山あい。井戸水で暮らす家",
      feats=["築130年の平屋", "月1万8千円で借りられる", "井戸と田畑つき"],
      eye="築130年を過ぎた平屋を月1万8千円で借りられる。水は井戸で、庭と田畑が広い。雨漏りがあり屋根と天井は直す前提になる。土砂災害特別警戒区域の中なので、借りる前に町へ聞くこと。",
      plan=None),
 dict(KW, id="shimane-kawamoto-r7-8", key="/akiya/599", pkey="599", place="因原", no="物件番号R7-8", deal="売買", price=300, price_text="300万円",
      built="1917年（大正6年）", year=1917, fa=None, la=None, cond=1, cnote="トイレ・浴室・台所は改修済みで、使うのに問題はない（掲載による）",
      structure="木造瓦平家建", rooms="4DK", util="公営水道、浄化槽", annex="駐車場、田・畑・山林（応相談）", access="スーパーや道の駅まで約1km、役場まで約6km",
      land_note="土地459.91㎡、延床85.95㎡（掲載の数値）。家財が残っている", must=["R7-8", "300万", "大正6年", "因原"], setting="village", snote="川本町因原の住宅地。傾斜地で眺めがよい",
      feats=["大正6年の平屋", "水回りは改修済み", "買い物は徒歩圏"],
      eye="大正6年の瓦葺きの平屋で、トイレと風呂と台所はもう直してある。スーパーや道の駅まで1kmほどで、山あいの古民家にしては暮らしやすい。家財が残っているので、片付けの段取りを先に聞くこと。",
      plan="pdf"),
 dict(KW, id="shimane-kawamoto-r6-8", key="/akiya/592", pkey="592", place="川本", no="物件番号R6-8", deal="売買", price=130, price_text="130万円",
      built="1945年（昭和20年）", year=1945, fa=82.38, la=None, cond=3, cnote="築80年ほどで経年劣化がある。改修すれば快適に住めると町は書く（掲載による）",
      structure="木造瓦葺2階建", rooms="5K", util="公営水道、汲み取りトイレ、光回線（要申込）", annex="駐車場なし（近くで借りる）", access="役場・病院・小学校の近く",
      land_note="土地210.22㎡（掲載の数値）。延床は1階49.33㎡・2階33.05㎡", must=["R6-8", "130万", "昭和20年", "82.38"], setting="town", snote="川本町の中心、川本地区の住宅地",
      feats=["昭和20年の2階建て", "役場や病院が近い", "130万円"],
      eye="終戦の年に建った2階建てで、役場も病院も小学校も近い町なかにある。古びているので手直しは要る。駐車場がないので、近くで借りられる場所を町に聞いておくこと。",
      plan="pdf"),
 dict(KW, id="shimane-kawamoto-r8-3", key="/akiya/616", pkey="616", place="三原", no="物件番号R8-3", deal="売買", price=120, price_text="120万円",
      built="1932年（昭和7年、一部昭和45年）", year=1932, fa=152.68, la=None, cond=2, cnote="台所・浴室・トイレなど水回りの改修が要る（掲載による）",
      structure="木造瓦平家建一部2階建", rooms="6DK", util="公営水道、汲み取りトイレ、光回線（要申込）", annex="駐車場、畑213㎡", access="町の中心部まで約12km、道の駅やスーパーまで約7km",
      land_note="宅地354.18㎡（掲載の数値）と畑213㎡", must=["R8-3", "120万", "昭和7年", "152.68", "三原"], setting="village", snote="川本町三原の農家集落。南向きで日当たりがよい",
      feats=["昭和7年の農家住宅", "6DKで150㎡", "南向きの畑つき"],
      eye="昭和7年の農家住宅で、6DK・150㎡と広い。南に開けていて日当たりと眺めがいい。かまどの残る土間の台所や水回りは直す前提。町の中心まで12kmあるので、車の暮らしになる。",
      plan="pdf"),
 dict(KW, id="shimane-kawamoto-r5-9", key="/akiya/582", pkey="582", place="三俣", no="物件番号R5-9", deal="売買", price=50, price_text="50万円",
      built="1946年（昭和21年）", year=1946, fa=77.68, la=585.61, cond=3, cnote="改修工事をすれば快適に暮らせると町は書く（掲載による）",
      structure="木造瓦葺平屋建", rooms="4K", util="公営水道、汲み取りトイレ、光回線（要申込）", annex="納屋37.02㎡、農業用の作業小屋、畑229㎡・田5,809㎡・山林9,744㎡",
      access="役場まで約4.8km、コンビニや道の駅まで約13km", land_note="宅地585.61㎡。田畑と山林もまとめて譲り受ける形", must=["R5-9", "50万", "昭和21年", "77.68", "585.61", "三俣"],
      setting="field", snote="川本町三俣。東が開けた日当たりのよい土地",
      feats=["50万円の平屋", "田畑と山林つき", "日当たりのよい高台"],
      eye="昭和21年の平屋が50万円で、田んぼ5,800㎡と山林9,700㎡がつく。農業を本気で始めたい人向け。元の掲載に間取り図はないので、内覧で部屋の並びを確かめること。",
      plan=None),
 dict(OK, id="shimane-okuizumo-273", key="/bank/19603", pkey="19603", place="高田", no="物件番号273", deal="売買", price=170, price_text="170万円",
      built="1930年", year=1930, fa=120.84, la=611.40, cond=2, cnote="", structure="木造（2階部あり）", rooms="4K", util="上水道、プロパンガス、汲み取り（洋式）、CATV",
      annex="ガレージ（普通車2台）、物置、庭", access="奥出雲町の高田。山深い集落", land_note="見学は日程調整が要る",
      must=["273", "170万円", "1930年", "611.40", "120.84", "高田"], setting="woods", snote="奥出雲町高田の山あい",
      feats=["昭和5年の家", "広い土間", "ガレージつき"],
      eye="昭和5年の家で、土間が広く、黒光りする板戸が残る。ガレージに車2台が入り、敷地は600㎡ある。トイレは汲み取りなので、浄化槽にするかを含めて費用を見ておくこと。",
      plan=1),
 dict(OK, id="shimane-okuizumo-206", key="/bank/19447", pkey="19447", place="上阿井", no="物件番号206", deal="売買", price=150, price_text="150万円",
      built="1930年", year=1930, fa=101.15, la=270.95, cond=2, cnote="", structure="木造2階建て", rooms="5LDK以上", util="簡易水道、下水道接続済み、水洗（洋式）、電気温水器",
      annex="物置。駐車場なし", access="田園の中を通る国道沿い", land_note="すぐに見学できる", must=["206", "150万円", "1930年", "270.95", "101.15", "上阿井"],
      setting="village", snote="奥出雲町上阿井。国道沿いの集落",
      feats=["昭和5年の家", "下水道つながり済み", "国道沿いで便利"],
      eye="昭和5年の家で、太い梁と座敷が残り、下水道にもうつながっている。国道沿いで出かけやすい。駐車場がないので、車をどこに置くかを町に聞くこと。",
      plan=1),
 dict(OK, id="shimane-okuizumo-261", key="/bank/18582", pkey="18582", place="横田", no="物件番号261", deal="売買", price=650, price_text="650万円",
      built="1949年（1998年増築）", year=1949, fa=192.22, la=208.07, cond=1, cnote="", structure="木造2階建て", rooms="3DK", util="上水道、浄化槽、水洗、灯油風呂",
      annex="庭、駐車場2台（土間に車を入れられる）", access="駅とスーパーが歩いて行ける", land_note="1998年に増築",
      must=["261", "650万円", "1949年", "208.07", "192.22", "横田"], setting="town", snote="奥出雲町横田の町なか。通りに面した町家",
      feats=["昭和24年の町家", "格天井の座敷", "駅とスーパーが徒歩圏"],
      eye="昭和24年の町家で、格天井の座敷と、車が入るほど広い土間がある。駅とスーパーが歩ける距離で、店や工房にも使える。水回りは新しくしてあり、そのまま住める。",
      plan=1),
 dict(OK, id="shimane-okuizumo-237", key="/bank/16879", pkey="16879", place="大呂", no="物件番号237", deal="売買", price=180, price_text="180万円",
      built="1889年（明治22年）", year=1889, fa=None, la=None, cond=2, cnote="", structure="木造", rooms="4DK", util="井戸水（一部町営水道）、下水道接続済み、水洗、灯油風呂、CATV",
      annex="蔵、小屋（状況により使える）", access="奥出雲町の大呂。たたら製鉄の里", land_note="面積は掲載に「154.44㎡」とだけある",
      must=["237", "180万円", "1889年", "154.44", "大呂"], setting="village", snote="奥出雲町大呂の田園",
      feats=["明治22年の古民家", "蔵つき", "下水道つながり済み"],
      eye="明治22年の古民家に蔵がつく。格子戸と広い座敷が残り、下水道につないで水洗にしてある。水は井戸と町営水道の併用なので、水質と量を見ておくこと。",
      plan=1),
 dict(OK, id="shimane-okuizumo-219", key="/bank/14604", pkey="14604", place="八川", no="物件番号219", deal="売買", price=100, price_text="100万円",
      built="1930年", year=1930, fa=145.89, la=859.83, cond=3, cnote="風呂とトイレは別棟（掲載による）", structure="木造2階建て", rooms="5K", util="簡易水道、汲み取りトイレ、灯油風呂",
      annex="土蔵", access="奥出雲町の八川。山あいの静かな集落", land_note="すぐに見学できる", must=["219", "100万円", "1930年", "859.83", "145.89", "八川"],
      setting="village", snote="奥出雲町八川の山あい",
      feats=["昭和5年の家", "土蔵つき", "敷地860㎡"],
      eye="昭和5年の家に土蔵がつき、敷地は860㎡ある。黒い梁の残る座敷は使えそうだが、風呂とトイレは別棟なので、母屋に水回りを入れる工事を考えておくこと。",
      plan=1),
]

CREDIT = {"sm_misato": "美郷町空き家バンク", "sm_kawamoto": "川本町空き家バンク（かわもとぐらし）", "sm_okumemo": "奥出雲町空き家バンク（おくいずも暮らしメモ）"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        if r["url"].rstrip("/").endswith(key):
            return r
    raise KeyError(key)


def pre_urls(bank, pkey):
    out = []
    for ln in (PRE / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey:
            out.append(a[-1])
    return list(dict.fromkeys(out))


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
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        u = pre_urls(q["bank"], q["pkey"])
        imgs, plans, ph = [], [], {}
        if q["src"] == "sm_misato":
            imgs = [{"url": x, "caption": ""} for x in u if x.endswith(".jpg")]
            plans = [{"url": x, "caption": "間取り図（元の掲載）", "plan": True} for x in u if x.endswith(".png")]
        elif q["src"] == "sm_kawamoto":
            imgs = [{"url": x, "try": [x.replace("/images/thumb/", "/images/original/")], "caption": ""} for x in u if "/images/thumb/" in x]
            pdfs = [x.split("#")[0] for x in u if x.split("#")[0].endswith(".pdf")]
            if q["plan"] == "pdf":
                assert pdfs, q["id"]
                ph.update(plan_pages=pdfs[:1], plan_page_nums=[0])
        else:
            big = lambda x: re.sub(r"-\d+x\d+(?=\.jpe?g$)", "", x)
            for i, x in enumerate(u):
                it = {"url": x, "try": [big(x)] if big(x) != x else [], "caption": ""}
                if i == q["plan"]:
                    it.update(caption="間取り図（元の掲載）", plan=True)
                    plans.append(it)
                else:
                    imgs.append(it)
        if q["plan"] is not None and q["plan"] != "pdf":
            assert plans, (q["id"], "plan")
        ph["images"] = imgs + plans
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の物件ページ", credit_url=r["url"], geo_q=p["geo_q"])
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("shimane", len(P))


if __name__ == "__main__":
    main()
