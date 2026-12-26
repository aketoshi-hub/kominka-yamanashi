"""福岡県・佐賀県の古民家を足す（12/26 の毎日2県）。
県のまとめサイトが読めないので市町の空き家バンクを直接たどった。
福岡：八女市の空き家バンク（八女移住計画 yame.travel/ijyu/vacants、fk_yame）。うきは・朝倉・添田・豊前は戦前の家なしか読めず。
佐賀：多久市（ゆるり多久 yururitaku.jp、sg_taku）、嬉野市（市の空き家物件検索、sg_ureshino）、太良町（登録物件PDF、sg_tara）。
外した：八女179（木・鉄骨造）・230/232/240/244（交渉中）、嬉野149（昭和44年築）・28278/116（登録カードに昭和40年代の築年）・167（築年なく古い家と言い切れない）・明治藁葺の物件（間取りを載せていない）。
値は data/raw/banks/*.json の本文から手で写し、check() で確かめる。写真の順は data/raw/preview/*.txt から取る。
  python3 scripts/add_fukuoka_saga.py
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
C = "2026-12-26"
Z = lambda s: unicodedata.normalize("NFKC", s)

YA = dict(pref="福岡県", muni="八女市", gun="", src="fk_yame", office="八女市定住対策課 定住対策係", tel="0943-24-8162")
TK = dict(pref="佐賀県", muni="多久市", gun="", src="sg_taku", office="多久市環境課 空き家・空き地対策係", tel="0952-75-8440")
UR = dict(pref="佐賀県", muni="嬉野市", gun="", src="sg_ureshino", office="嬉野市秘書広報課 移住定住担当", tel="0954-27-7341")
TA = dict(pref="佐賀県", muni="太良町", gun="藤津郡", src="sg_tara", office="(株)まごころ不動産（太良町空き家情報バンクの取扱い）", tel="0954-69-0069",
          list_url="https://www.town.tara.lg.jp/kurashi/_3629/_1661/_1987.html")
YH = "資料に記載なし。地図で確認"

P = [
 dict(YA, id="fukuoka-yame-247", key="1030", place="津江", geo="八女市津江", no="物件番号247", deal="売買", price=600, price_text="600万円", built="明治6年（1873年）", year=1873,
      fa=95.85, la=566.08, cond=2, cnote="長く使っておらず、上水道は通水を確かめていない。設備は動作確認が要る（掲載による）", structure="木造瓦葺2階建て", rooms="",
      util="上水道、汲み取り（簡易水洗）、電気温水器", annex="倉庫、駐車3台、庭", access="川崎病院前バス停まで0.9km",
      hazard="浸水想定区域（0.5m〜3.0m未満）", land_note="西側の道路に接する旗竿地。建物まで車で入るには倉庫の一部解体か減築が要るかもしれない（掲載による）。現状渡し",
      must=["物件番号247", "600万円", "明治6年", "566.08", "95.85"], setting="town", snote="八女市津江。閑静な住宅街", feats=["明治6年の家", "敷地566㎡", "洗面室が2つ"],
      eye="明治6年の家が、八女の街に近い住宅地に残っている。敷地は566㎡と広く、8帖の続き間と広縁がある。旗竿地で、車を入れるには倉庫を少し削る必要があるかもしれない。そこを先に見ておくこと。"),
 dict(YA, id="fukuoka-yame-223", key="1012", place="長野", geo="八女市長野", no="物件番号223", deal="売買", price=600, price_text="600万円", built="大正11年（1922年）", year=1922,
      fa=141.15, la=448.24, cond=1, cnote="増築や改修をしていて状態は比較的よい。所有者が時々泊まるので設備は動いている。ブロック塀は古い（掲載による）", structure="木造瓦葺2階建て", rooms="",
      util="上水道、汲み取り（落下式）、プロパンガス", annex="インナーガレージ、道向かいに車庫兼倉庫、駐車3台", access="長野バス停まで0.3km",
      hazard=YH, land_note="道向かいの宅地55.00㎡も含む（掲載による）。現状渡し", must=["物件番号223", "600万円", "大正11年", "448.24", "141.15"],
      setting="village", snote="八女市長野。灯籠の町", feats=["大正11年の2階建て", "8帖の続き間", "ガレージと倉庫つき"],
      eye="大正11年の家で、手を入れながら住み継がれてきた。8帖の続き間に2階の10帖、インナーガレージに道向かいの倉庫まである。所有者が今も時々泊まっていて、設備は生きている。古いブロック塀は早めに直すこと。"),
 dict(YA, id="fukuoka-yame-163", key="1003", place="黒木町本分", geo="八女市黒木町本分", no="物件番号163", deal="売買", price=400, price_text="400万円", built="大正14年（1925年、昭和51年増築）", year=1925,
      fa=199.00, la=576.01, cond=2, cnote="空き家になって長く、設備は使えるか確かめが要る（掲載による）", structure="木造瓦葺2階建て", rooms="",
      util="井戸水、汲み取り、電気給湯器", annex="物置、駐車3台、庭（家庭菜園の場所あり）", access="上本分バス停まで0.2km",
      hazard=YH, land_note="前面道路が狭く、建て直すならセットバックが要る（掲載による）。現状渡し", must=["物件番号163", "400万円", "大正14年", "576.01", "145.45", "53.55"],
      setting="town", snote="八女市黒木町。町の中心に近い", feats=["築100年の2階建て", "土間が残る", "2階に16帖の納戸"],
      eye="黒木の町に近い築100年の家。土間が二つ残り、2階には16帖の納戸がある。敷地は576㎡で菜園もできる。水は井戸。400万円で、昔の造りをそのまま触れる家。"),
 dict(YA, id="fukuoka-yame-215", key="1009", place="上陽町下横山", geo="八女市上陽町下横山", no="物件番号215", deal="売買", price=500, price_text="500万円", built="不明（古民家と掲載）", year=None,
      fa=104.95, la=534.55, cond=2, cnote="長く使っておらず、設備は不具合があるかもしれない（掲載による）", structure="木造瓦葺2階建て", rooms="",
      util="上水道、汲み取り（簡易水洗）、プロパンガス", annex="付属建物、東側に倉庫、駐車4台以上、庭", access="大瀬バス停まで0.8km",
      hazard="土砂災害警戒区域（急傾斜地の崩壊・土石流）", land_note="家曳をしたあと、昭和50年ごろに増築した可能性が高い（掲載による）。敷地への道は少し狭いが、敷地内で車の向きを変えられる。現状渡し",
      must=["物件番号215", "500万円", "古民家", "534.55", "104.95"], setting="village", snote="八女市上陽町。日当たりのよい静かな場所", feats=["上陽の古民家", "縁側と板の間", "敷地534㎡"],
      eye="上陽町の中心近くにある古民家で、縁側と板の間、続き間が残っている。日当たりがよく、敷地も広い。築年は分からず、家ごと引いて動かした跡があるという。床下と柱の足元を見てから決めること。"),
 dict(YA, id="fukuoka-yame-246", key="1029", place="立花町北山", geo="八女市立花町北山", no="物件番号246", deal="売買", price=190, price_text="190万円", built="昭和25年（1950年）", year=1950,
      fa=92.40, la=150.00, cond=3, cnote="台所の天井と床にシミ、トイレと給湯器の故障、2階屋根の下地の腐食がある（掲載による）", structure="木造セメント瓦葺2階建て", rooms="",
      util="上水道（休止中）、汲み取り（簡易水洗）、電気給湯器（故障中）", annex="物置、駐車2台", access="山下バス停まで0.7km",
      hazard=YH, land_note="元店舗を住まいに直した家。宅地61.00㎡も含む（掲載による）。現状渡し", must=["物件番号246", "190万円", "昭和25年", "150.00", "92.40"],
      setting="village", snote="八女市立花町北山。果樹の里", feats=["元店舗の家", "2階のバルコニーから果樹と山", "190万円"],
      eye="昭和25年の元店舗を住まいに直した家で、間取りが少し変わっている。2階のバルコニーから北山の果樹園と山が見える。直す所は多いが190万円。小中学校が近い。"),
 dict(YA, id="fukuoka-yame-220", key="1010", place="本", geo="八女市本", no="物件番号220", deal="売買", price=300, price_text="300万円", built="昭和25年（1950年）", year=1950,
      fa=153.14, la=277.55, cond=2, cnote="長く使っておらず、設備は不具合があるかもしれない（掲載による）", structure="木造瓦葺2階建て", rooms="6DK",
      util="井戸水、水洗（浄化槽）、灯油ボイラー", annex="倉庫、縦に3台駐車、庭", access="本村バス停まで0.5km",
      hazard=YH, land_note="奥の農地（地目は山林）は別の所有者だが、まとめて売ることを考えている。物件までの道に狭い所がある（掲載による）",
      must=["物件番号220", "300万円", "昭和25年", "277.55", "153.14"], setting="village", snote="八女市本。閑静な住宅地", feats=["昭和25年の6DK", "隣の農地もまとめて買える", "300万円"],
      eye="昭和25年の瓦葺きの2階建てで、6DKと部屋が多い。奥の農地も一緒に買えるかもしれず、菜園を広げたい人に向く。道が狭い所があり、大きな車は入りにくい。"),
 dict(TK, id="saga-taku-368", key="368", place="多久町", geo="多久市多久町", no="登録番号368", deal="売買", price=150, price_text="150万円", built="1945年（昭和20年）", year=1945,
      fa=84.63, la=484.73, cond=2, cnote="一部の天井・壁に穴、建具の建付けが悪い所がある（掲載による）", structure="木造平屋", rooms="6DK",
      util="上水道、汲み取り、灯油の風呂、ガスのキッチン", annex="駐車2台、庭", access="駅まで1.1km、バス停まで0.45km",
      hazard="急傾斜地の特別警戒区域・警戒区域を一部含む（掲載による）", land_note="地目は宅地", must=["登録番号368", "150万円", "1945", "484.73", "84.63"],
      setting="village", snote="多久市多久町。保育園まで150m", feats=["昭和20年の平屋", "6DK", "150万円"],
      eye="昭和20年の平屋で6DK、敷地は484㎡ある。150万円。天井と壁に穴があり、建具も直す必要がある。急傾斜地の区域に一部かかるので、裏の斜面を見ておくこと。"),
 dict(TK, id="saga-taku-339", key="340", place="多久町", geo="多久市多久町", no="登録番号339", deal="売買", price=70, price_text="70万円", built="1945年（昭和20年）", year=1945,
      fa=56.05, la=156.61, cond=2, cnote="建具の建付けが悪い所があり、給湯器は交換が要る（掲載による）", structure="木造平屋", rooms="3DK",
      util="上水道、汲み取り、ガス", annex="駐車場なし。北側に約25〜30㎡の空き地", access="駅まで1.2km、バス停まで0.2km",
      hazard="土砂災害の区域には入っていない（掲載による）", land_note="移転登記の費用は買主負担（掲載による）", must=["登録番号339", "70万円", "1945", "156.61", "56.05"],
      setting="town", snote="多久市多久町。1km以内に店がそろう", feats=["昭和20年の小さな平屋", "70万円", "店が近い"],
      eye="昭和20年の小さな平屋が70万円。3DKで、一人か二人の暮らしにちょうどいい。コンビニもドラッグストアも1km以内。給湯器は替える前提で考えること。"),
 dict(TK, id="saga-taku-34", key="34", place="東多久町大字別府", geo="多久市東多久町大字別府", no="登録番号34", deal="売買", price=650, price_text="650万円", built="大正元年（1912年）", year=1912,
      fa=178.5, la=733.49, cond=2, cnote="離れの風呂は全面改修が要り、板の間の床も直す必要がある（掲載による）", structure="木造2階建て", rooms="5K",
      util="上水道以外の水、汲み取り、ガス", annex="納屋などの別棟", access="駅まで0.4km、バス停まで0.1km",
      hazard="土砂災害の区域には入っていない（掲載による）", land_note="地目は宅地", must=["登録番号34", "650万円", "大正元年", "733.49", "178.5"],
      setting="town", snote="多久市東多久町別府。駅まで400m", feats=["大正元年の2階建て", "敷地733㎡", "駅もスーパーも近い"],
      eye="大正元年の2階建てで、敷地は733㎡。駅まで400m、スーパーも病院もすぐ近く。離れの風呂と板の間の床は直す必要がある。町なかで広い古い家を探す人に向く。"),
 dict(UR, id="saga-ureshino-168", key="_32966.html", place="塩田町塩田津", geo="嬉野市塩田町大字馬場下甲", no="ページ 32966（登録カードの登録No.168）", deal="売買", price=850, price_text="850万円", built="不明（古民家と掲載）", year=None,
      fa=135.53, la=841.47, cond=2, cnote="内部はフローリングやトイレをリフォーム済み。多少の補修が要る（掲載による）", structure="木造2階建て", rooms="",
      util="上水道、水洗トイレ、プロパンガス、オール電化", annex="井戸、駐車4台、庭、付属建物", access="塩田町の中心部。市役所・学校・図書館が歩いて行ける",
      hazard="土砂災害特別警戒区域（急傾斜地の崩壊）。家屋を除く部分が浸水想定区域（0.5m〜3.0m未満）", land_note="重要伝統的建造物群保存地区の中にあり、内外の改修には制限がある（補助金あり）。隣の宅地・雑種地約733㎡と付属建物も含む（掲載による）",
      must=["850万円", "古民家", "841.47", "135.53"], setting="town", snote="嬉野市塩田町。白壁の商家が並ぶ塩田津の高台", feats=["重伝建の塩田津", "2階に大広間と立派な梁", "神社と保育園の隣"],
      eye="白壁の商家が並ぶ塩田津の、メイン通りから少し入った高台にある古民家。2階の和室は引き戸で仕切った大広間で、太い梁が見える。保存地区なので外観は勝手に変えられないが、補助金がある。宿を開きたくなる家。"),
 dict(TA, id="saga-tara-115", key="125311111654", place="大字多良", geo="藤津郡太良町大字多良", no="物件No.115", deal="賃貸", price=None, price_text="月2万円（賃貸）", built="昭和23年（1948年）", year=1948,
      fa=87.63, la=240.71, cond=2, cnote="家財を片付けたあと、今の状態のまま引き渡す。借主が自由に改修してよい（掲載による）", structure="木造2階建て", rooms="4K",
      util="公共水道、簡易水洗、プロパンガス、灯油の風呂", annex="倉庫", access="JR多良駅まで2.2km",
      hazard=YH, land_note="問い合わせは町の空き家情報バンクに登録した(株)まごころ不動産へ（町のページによる）", must=["昭和23年", "87.63", "240.71", "20,000"],
      setting="village", snote="太良町多良の片峰地区。有明海に面した町", feats=["昭和23年の2階建て", "月2万円", "借主が自由に改修できる"],
      eye="昭和23年の2階建てを月2万円で借りられる。家財を片付けたあとの引き渡しで、借りた人が好きに直してよい。仏間と床の間のある和室が三つ続く。有明海の町で、まず借りて暮らしてみたい人に。"),
]

CREDIT = {"fk_yame": "八女市空き家バンク（八女移住計画）", "sg_taku": "多久市空き家バンク（ゆるり多久）", "sg_ureshino": "嬉野市空き家・空き地バンク", "sg_tara": "太良町空き家情報バンク"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        u = r["url"]
        if u.endswith(key) or re.search(r"/" + re.escape(key) + r"(/|\.pdf)?$", u):
            return r
    raise KeyError(key)


def pre(bank, pkey):
    out = []
    for ln in (PRE / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey and len(a) >= 5:
            out.append((int(a[1]), a[-1]))
    return out


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    if q["src"] == "fk_yame":
        assert "【交渉中】" + q["no"] not in body[:600], q["id"]
    if q["src"] == "sg_ureshino":
        assert not re.search("成約|交渉中", body[:1500]), q["id"]


def images(q, r):
    if q["src"] == "fk_yame":
        rows = [(i, u) for i, u in pre("fk_yame", q["key"]) if "responsive_images" in u]
        big = [u for _, u in rows][:-1]  # 最後の大きい画像は敷地配置図（地図）なので外す
        plan, photos = big[1], [big[0]] + big[2:]
        return [{"url": u, "caption": ""} for u in photos[:13]] + [{"url": plan, "caption": "間取り図（元の掲載）", "plan": True}]
    if q["src"] == "sg_taku":
        out, plan = [], []
        for u in r["imgs"]:
            if "位置図" in u:
                continue
            if "間取り" in u or "-zu-" in u:
                plan.append({"url": u, "caption": "間取り図（元の掲載）", "plan": True})
            else:
                out.append({"url": u, "caption": ""})
        assert plan, q["id"]
        return out + plan
    if q["src"] == "sg_ureshino":
        rows = [u for _, u in pre("sg_ureshino", q["key"].replace(".", "_")) if not u.endswith("#p")]
        PLAN = {"_32966.html": ["126619141951.jpg"]}[q["key"]]
        return [{"url": u, "caption": ""} for u in rows if not any(u.endswith(x) for x in PLAN)] + \
               [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in rows if any(u.endswith(x) for x in PLAN)]
    return None


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q["src"]), q["key"])
        check(q, r["body"])
        geo = q["pref"] + q["geo"] if q["muni"] in q["geo"] else q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": q.get("list_url") or r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q.get("list_url"):
            p["pdf"] = r["url"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        imgs = images(q, r)
        ph = {"images": imgs} if imgs else {"pdf": r["url"], "plan_pages": [r["url"]], "plan_page_nums": [0]}
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=p.get("pdf") or p["url"], geo_q=geo)
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("fukuoka/saga", len(P))


if __name__ == "__main__":
    main()
