"""鹿児島県・栃木県の古民家を足す（12/29 の毎日2県）。
鹿児島：県のまとめ（kagoshima-iju.jp）は市町村へのリンクだけ。出水市（kg_izumi、物件ページは写真と物件PDFだけで、数字はPDFにある→ pdf で照合）、
  南大隅町（kg_mosumi、一覧表＋空き家調査カードPDF。間取り図があるのは277だけ。古い登録のPDFは読めなかった）。
栃木：県の「とちぎ空き家サイト」tochigi-akiya.pref.tochigi.lg.jp（tg_pref_old、?sort_order=5 で築年の古い順、写真は open-img-viewer、_02 が間取り）、
  日光市（tg_nikko・tg_nikko2、recruit.php/3、2枚目の物件画像が間取り）。那須烏山（大正8年）は「画像の転用・転載はご遠慮ください」なので使わない。
値は data/raw/banks/*.json と data/raw/links/{izumi,mosumi}.txt から手で写し、check() で確かめる。
  python3 scripts/add_kagoshima_tochigi.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw"
C = "2026-12-29"
Z = lambda s: unicodedata.normalize("NFKC", s)
IZ = "https://www.city.kagoshima-izumi.lg.jp/files/SpcDocumentDetail/"
IZO = dict(pref="鹿児島県", muni="出水市", gun="", src="kg_izumi", office="出水市建築住宅課（空き家バンク）", tel="0996-63-4066", structure="木造平屋建て", rooms="")
TP = "https://tochigi-akiya.pref.tochigi.lg.jp/bank/detail/"

P = [
 dict(IZO, id="kagoshima-izumi-126", page="page_012699", pdf=IZ + "166/SpcDocumentDetail_166141_file.pdf", place="野田町上名", no="No.126", deal="売買", price=180, price_text="180万円（農地込み、価格交渉可）",
      built="1930年（昭和5年）", year=1930, fa=86.21, la=431.64, util="上水道、浄化槽、洋式トイレ、灯油の風呂、プロパンガス", cond=2, cnote="小規模な改修が要る（掲載による）",
      annex="倉庫、駐車1台", access="資料に記載なし", hazard="資料に記載なし。地図で確認", land_note="金額は農地込み。価格交渉可。家庭菜園ができる（掲載による）",
      setting="village", snote="出水市野田町上名。山あいの集落", feats=["昭和5年の平屋", "180万円、農地込み", "倉庫と菜園つき"],
      eye="昭和5年の平屋が、農地込みで180万円。値段の相談にも乗ってもらえる。台所と和室が田の字に並ぶ素直な間取りで、倉庫と畑もついてくる。",
      must=["126", "180万円", "86.21", "431.64", "昭和5年"]),
 dict(IZO, id="kagoshima-izumi-124", page="page_011105", pdf=IZ + "144/SpcDocumentDetail_144493_file.pdf", place="下知識町", no="No.124", deal="賃貸", price=None, price_text="月3万7千円（賃貸、共益費2千円を含む）",
      built="1929年（昭和4年）", year=1929, fa=52.89, la=1363.43, util="上水道、浄化槽・水洗トイレ、プロパンガス", cond=2, cnote="小規模な改修が要る（掲載による）",
      annex="駐車スペース", access="資料に記載なし", hazard="資料に記載なし。地図で確認", land_note="賃貸（共益費2,000円を含む）（掲載による）",
      setting="town", snote="出水市下知識町。市街地に近い住宅地", feats=["昭和4年の平屋", "月3万7千円", "敷地1,363㎡"],
      eye="昭和4年の小さな平屋を月3万7千円で借りられる。家は52㎡とこぢんまりしているが、敷地は1,363㎡と広い。トイレは水洗。",
      must=["124", "37000円", "52.89", "1363.43", "昭和4年"]),
 dict(IZO, id="kagoshima-izumi-123", page="page_011104", pdf=IZ + "144/SpcDocumentDetail_144483_file.pdf", place="上鯖渕", no="No.123", deal="売買", price=70, price_text="70万円",
      built="1945年（昭和20年）", year=1945, fa=84.48, la=4016, structure="木造2階建て", util="上下水道、和式トイレ、灯油の風呂、プロパンガス", cond=3, cnote="大規模な改修が要る（掲載による）",
      annex="物置、駐車スペース、菜園197㎡", access="資料に記載なし", hazard="家の裏に高さ約5mの崖がある（掲載による）。地図でも確認",
      land_note="敷地4,016㎡のうち農地2,505㎡・山林596㎡（掲載による）", setting="village", snote="出水市上鯖渕。農地と山林に囲まれた家",
      feats=["昭和20年の2階建て", "70万円", "農地と山林つき4,016㎡"], eye="昭和20年の2階建てが70万円。敷地は4,016㎡あり、うち2,505㎡が農地、596㎡が山林。家の裏に5mほどの崖があり、改修は大がかりになる。",
      must=["123", "70万円", "84.48", "4016", "昭和20年"]),
 dict(IZO, id="kagoshima-izumi-092", page="page_07209", pdf=IZ + "102/SpcDocumentDetail_102952_file.pdf", place="野田町上名", no="No.092", deal="売買", price=400, price_text="400万円",
      built="1950年（昭和25年）", year=1950, fa=124.04, la=1200.37, util="上水道、浄化槽・水洗トイレ、ガスの風呂、プロパンガス", cond=3, cnote="大規模な改修が要る（掲載による）",
      annex="物置、駐車スペース", access="資料に記載なし", hazard="資料に記載なし。地図で確認", land_note="家庭菜園ができる（掲載による）",
      setting="village", snote="出水市野田町上名", feats=["昭和25年の平屋", "敷地1,200㎡", "続き間の和室"],
      eye="昭和25年の平屋で、和室が続き間で並ぶ。敷地は1,200㎡あり、畑も物置もある。水回りは水洗で、大きく直すのは床と内装。",
      must=["092", "400万円", "124.04", "1200.37", "昭和25年"]),
 dict(pref="鹿児島県", muni="南大隅町", gun="肝属郡", src="kg_mosumi", id="kagoshima-minamiosumi-277", key="akiya277.pdf", place="佐多伊座敷", no="NO.277", deal="売買・賃貸",
      price=200, price_text="200万円。賃貸なら月3万円", built="1929年（昭和4年）", year=1929, fa=148.76, la=None, rooms="6部屋", structure="木造平屋建て",
      util="水洗トイレ", cond=2, cnote="荷物はなし。状態は内見で確かめること（掲載による）", annex="", access="資料に記載なし", hazard="資料に記載なし。地図で確認",
      land_note="ペットは室内なら可（掲載による）。条件の交渉・契約は当事者どうしで行う", setting="village", snote="南大隅町佐多伊座敷。本土最南端の佐多の集落",
      feats=["昭和4年の平屋", "6部屋", "買っても借りてもいい"], eye="本土最南端の町、佐多の集落にある昭和4年の平屋。6部屋あり、荷物は片付いている。200万円で買うことも、月3万円で借りることもできる。",
      must=["277", "2000000", "30000", "昭和4", "佐多伊座敷"], office="南大隅町企画観光課ふるさと創生係（空き家バンク）", tel="0994-24-3113"),
 dict(pref="栃木県", muni="鹿沼市", gun="", src="tg_pref_old", id="tochigi-kanuma-092053028", key="7ece78c9-6e67-41a0-afd1-39fb0e5d8b5e", place="深津", no="物件No.092053028", deal="売買",
      price=2226, price_text="2,226万円", built="築144年（掲載による）", year=1882, fa=183.0, la=2452.0, rooms="3LDK", structure="木造",
      util="浄化槽、風呂あり。電気・ガス・水道・トイレは「なし」と掲載", cond=3, cnote="電気・水道・トイレが「なし」の掲載。住めるようにするには設備から入れ直す", annex="馬屋・物置（間取り図による）、駐車3台以上",
      access="小学校まで約0.4km、駅まで約4.4km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街化調整区域（掲載による）",
      setting="village", snote="鹿沼市深津。敷地2,452㎡の農家", feats=["築144年の農家", "土間と馬屋が残る", "敷地2,452㎡"],
      eye="築144年、明治の農家。大きな土間と玄関土間、馬屋が残り、居間は板の間。設備は電気から入れ直しになるが、これだけの骨組みはもう新しくは建たない。",
      must=["092053028", "2226万円", "183.00", "2452.00", "144年"], office="（有）かぬまライフサービス（鹿沼市空き家バンクの担当業者）", tel="0289-63-1111"),
 dict(pref="栃木県", muni="矢板市", gun="", src="tg_pref_old", id="tochigi-yaita-0921180004", key="323a4d52-7aea-4d6e-ad36-a2d90aaeddfb", place="東泉", no="物件No.0921180004", deal="売買",
      price=700, price_text="700万円", built="築100年（掲載による）", year=1926, fa=125.0, la=560.0, rooms="6LDK超", structure="木造",
      util="電気、水道、浄化槽、洋式トイレ、風呂", cond=2, cnote="掲載に補修の記載なし。内覧で確かめること", annex="駐車場、庭",
      access="小学校まで約0.5km、病院まで約0.4km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="非線引き区域（掲載による）",
      setting="village", snote="矢板市東泉。病院も小学校も近い", feats=["築100年の家", "6LDK超の部屋数", "水洗トイレ"],
      eye="築100年の家で、部屋数は6LDKを超える。トイレは洋式の水洗で、小学校も病院も歩いて行ける。広さを生かして家族で住むのに向く。",
      must=["0921180004", "700万円", "125.00", "560.00", "100年"], office="（株）栃商（矢板市空き家バンクの担当業者）", tel="0287-43-2534"),
 dict(pref="栃木県", muni="鹿沼市", gun="", src="tg_pref_old", id="tochigi-kanuma-092053148", key="0b34f2f2-80f3-402c-9192-3787526d8539", place="三幸町", no="物件No.092053148", deal="売買",
      price=300, price_text="300万円", built="築81年（掲載による）", year=1945, fa=123.0, la=396.0, rooms="5K", structure="木造",
      util="電気、公営水道、本下水、和式トイレ、プロパンガス、風呂", cond=2, cnote="掲載に補修の記載なし。内覧で確かめること", annex="庭（駐車場なし）",
      access="駅まで約0.4km、スーパーまで約0.5km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街化区域・第二種中高層住居専用地域（掲載による）",
      setting="town", snote="鹿沼市三幸町。駅まで歩ける町なか", feats=["築81年の家", "駅まで400m", "300万円"],
      eye="築81年の家が駅から400mの町なかに300万円で出ている。店も病院も近く、車がなくても暮らせる。駐車場はない。",
      must=["092053148", "300万円", "123.00", "396.00", "81年"], office="（株）イエステーション鹿沼店（鹿沼市空き家バンクの担当業者）", tel="0289-77-5565"),
 dict(pref="栃木県", muni="鹿沼市", gun="", src="tg_pref_old", id="tochigi-kanuma-092053084", key="c3b1df50-304c-4697-ba38-5cc260ef12c4", place="府所本町", no="物件No.092053084", deal="売買",
      price=540, price_text="540万円", built="築76年（掲載による）", year=1950, fa=131.0, la=443.0, rooms="", structure="木造",
      util="掲載では電気・ガス・水道・下水とも「なし」", cond=3, cnote="設備は「なし」の掲載。内覧で確かめること", annex="",
      access="駅まで約0.7km、バス停まで約0.1km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="市街化区域・近隣商業地域（掲載による）",
      setting="town", snote="鹿沼市府所本町。旧市街の商業地", feats=["築76年の家", "近隣商業地域", "駅まで700m"],
      eye="築76年の家が鹿沼の旧市街、近隣商業地域にある。店を開くこともできる場所で、駅まで700m。設備は入れ直す前提で考えたい。",
      must=["092053084", "540万円", "131.00", "443.00", "76年"], office="八汐土地開発（株）（鹿沼市空き家バンクの担当業者）", tel="0289-62-5472"),
 dict(pref="栃木県", muni="日光市", gun="", src="tg_nikko", id="tochigi-nikko-174", key="646", place="滝ヶ原", no="174", deal="売買",
      price=850, price_text="850万円", built="1910年（明治43年）", year=1910, fa=176.88, la=538.84, rooms="6DK", structure="木造平屋建て",
      util="簡易水道、浄化槽・水洗トイレ、灯油の風呂、プロパンガス", cond=2, cnote="多少の補修が要る。費用は入居者負担（掲載による）", annex="倉庫、蔵、駐車スペース、庭",
      access="今市駅まで18km、小来川地区センターまで6.8km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="定期的に管理されている（掲載による）",
      setting="woods", snote="日光市滝ヶ原。小来川の山奥", feats=["明治43年の大きな平屋", "蔵と倉庫つき", "山奥の静かな場所"],
      eye="明治43年の大きな平屋で、蔵と倉庫もある。山奥の静かな場所で、二地域居住や趣味の拠点にちょうどいい。トイレは水洗。",
      must=["174", "850万円", "176.88", "538.84", "1910年"], office="（有）エイトホーム（日光市空き家バンクの担当業者）", tel="0288-21-5588"),
 dict(pref="栃木県", muni="日光市", gun="", src="tg_nikko2", id="tochigi-nikko-123", key="581", place="長畑", no="123", deal="賃貸",
      price=None, price_text="月7万円（賃貸）", built="1897年（明治30年。1988年に増築）", year=1897, fa=176.05, la=793.38, rooms="板の間5・和室5・台所", structure="木造平屋建て",
      util="井戸水、水洗（洋式）トイレ、灯油の風呂、プロパンガス", cond=2, cnote="多少の補修が要る。費用は所有者負担（掲載による）", annex="物置、駐車スペース、庭",
      access="下野大沢駅まで5.8km、猪倉小学校まで1.3km（掲載による）", hazard="資料に記載なし。地図で確認", land_note="敷金・礼金各1か月、別途仲介手数料。民泊には使えない（掲載による）",
      setting="village", snote="日光市長畑。今市の里山", feats=["明治30年の平屋", "囲炉裏の板の間", "補修は所有者負担"],
      eye="明治30年の平屋を月7万円で借りられる。囲炉裏のある板の間と和室が5つずつ。補修は所有者持ちなので、借りてすぐ古民家の暮らしに入れる。",
      must=["123", "70000円", "176.05", "793.38", "1897年"], office="星住宅（有）（日光市空き家バンクの担当業者）", tel="0288-22-8681"),
]

CREDIT = {"kg_izumi": "出水市空き家バンク", "kg_mosumi": "南大隅町空き家バンク", "tg_pref_old": "とちぎ空き家サイト（栃木県空き家バンク）", "tg_nikko": "日光市空き家バンク", "tg_nikko2": "日光市空き家バンク"}


def bank(b):
    return json.loads((RAW / "banks" / f"{b}.json").read_text(encoding="utf-8"))["details"]


def pre(bank, pkey):
    out, seen = [], set()
    for ln in (RAW / "preview" / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey and len(a) >= 5 and (int(a[1]), a[-1]) not in seen:
            seen.add((int(a[1]), a[-1])); out.append((int(a[1]), a[-1]))
    return out


def pdf_text(name, url):
    s = (RAW / "links" / f"{name}.txt").read_text(encoding="utf-8")
    blk = s.split("=== " + url)[1].split("\n=== ")[0]
    return blk


def check(q, text):
    bz = Z(re.sub(r"\s+", "", text)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    assert not re.search("交渉中|商談中|成約|契約済", bz[:3000]), q["id"]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        cap = lambda u, pl: {"url": u, "caption": "間取り図（元の掲載）", "plan": True} if pl else {"url": u, "caption": ""}
        ps = {}
        if q["src"] == "kg_izumi":
            url = f"https://www.city.kagoshima-izumi.lg.jp/page/{q['page']}.html"
            check(q, pdf_text("izumi", q["pdf"]))
            ps = {"pdf": q["pdf"], "pdf_min": [200, 150], "plan_pages": [q["pdf"]], "plan_page_nums": [0]}
        elif q["src"] == "kg_mosumi":
            url = "https://www.town.minamiosumi.lg.jp/kikaku/kurashi/sumai/akiya/documents/" + q["key"]
            check(q, pdf_text("mosumi", url))
            ps = {"pdf": url, "pdf_min": [200, 150], "plan_pages": [url], "plan_page_nums": [1]}
        else:
            r = next(x for x in bank(q["src"]) if re.search(r"/" + re.escape(q["key"]) + r"(\?|$)", x["url"]))
            url = r["url"]
            check(q, r["body"])
            if q["src"] == "tg_pref_old":
                rows = [u for i, u in pre(q["src"], q["key"].replace("-", "_")) if "open-img-viewer" in u]
                imgs = [cap(u, False) for u in rows if "_02." not in u] + [cap(u, True) for u in rows if "_02." in u]
            else:
                rows = [u for i, u in pre(q["src"], q["key"]) if "/material/recruit/" in u]
                imgs = [cap(u, False) for u in rows[:1] + rows[2:]] + [cap(rows[1], True)]
            assert sum(1 for i in imgs if i.get("plan")) == 1 and len(imgs) >= 2, (q["id"], imgs)
            ps = {"images": imgs}
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": url, "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q["src"] == "kg_izumi":
            p["pdf"] = q["pdf"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = dict(ps, credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=url, geo_q=geo)
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("kagoshima/tochigi", len(P))


if __name__ == "__main__":
    main()
