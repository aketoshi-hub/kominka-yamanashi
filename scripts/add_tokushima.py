"""徳島県の古民家を足す（12/24 の毎日2県）。
県の移住サイト「住んでみんで徳島で！」の住まいページから市町の空き家バンクをたどり、
美馬市空き家バンク（mima-akiyabank.com、交渉状況が「受付中」のもの）の戦前・築年不明の古民家を選んだ。
三好市は物件資料PDFを全部見たが戦前とわかる家がなく、海陽町・勝浦町などは築年の古い物件が見つからなかった。
値は data/raw/banks/tk_mima.json の本文から手で写し、check() で確かめる。写真の順は data/raw/preview/tk_mima.txt から取る（6枚目が間取り図）。
  python3 scripts/add_tokushima.py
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
PREF = "徳島県"
MM = dict(muni="美馬市", src="tk_mima", bank="tk_mima", office="美馬市移住交流センター（美馬市空き家バンク）", tel="0883-53-0370", deal="売買")
NOTE_UNK = "元の掲載では建築時期が「不明」。古民家として登録されている"

P = [
 dict(MM, id="tokushima-mima-043", key="043", place="脇町字西赤谷", no="登録番号043", price=200, price_text="200万円", built="1865年（慶応元年）", year=1865,
      fa=209.08, la=919.39, cond=3, cnote="雨漏りがあり、大幅な補修が要る。現状のまま引き渡し（掲載による）", structure="木造2階建て", rooms="和室7室（8・8・6・6・6・4・3）、2階板間27畳",
      util="上水道と井戸、浄化槽、水洗トイレ（洋式）、プロパンガス", annex="駐車スペースあり", access="穴吹駅から車で9分、脇町ICから車で4分",
      land_note="", must=["043", "200万円", "慶応元（1865）年", "919.39", "209.08", "受付中"],
      setting="village", snote="美馬市脇町の西赤谷。吉野川の北側の山すそ", feats=["慶応元年の旧家", "2階に27畳の板間", "200万円"],
      eye="慶応元年に建った旧家で、和室が7つに、2階は27畳の板の間がひと続き。黒い梁が見える。雨漏りがあり大きく手を入れる前提の家なので、屋根を先に見ること。井戸も残っている。"),
 dict(MM, id="tokushima-mima-162", key="162", place="穴吹町穴吹", no="登録番号162", price=95, price_text="95万円", built="100年以上前（掲載による）", year=1920,
      fa=76.03, la=386.51, cond=2, cnote="築100年を超え、建具の傾きがある（掲載による）", structure="木造平屋建", rooms="3LDK（和8・6・6、LDK10、納戸4.2）",
      util="上水道、汲み取り（簡易水洗・洋式）、プロパンガス", annex="駐車2台ほど（大きな車は難しい）", access="穴吹駅から車で6分、脇町ICから車で11分",
      land_note="", must=["162", "95万円", "100年以上前", "386.51", "76.03", "受付中"],
      setting="village", snote="美馬市穴吹町の遠所。小中学校まで歩いて15分ほど", feats=["築100年超の平屋", "95万円", "3LDKで暮らしやすい広さ"],
      eye="築100年を超える平屋が95万円。部屋は3LDKで、一人や二人で暮らすのにちょうどいい。建具の傾きがあるので、内覧で床と柱の具合を見ること。道が狭く、大きな車は入りにくい。"),
 dict(MM, id="tokushima-mima-154", key="154", place="穴吹町三島字小島", no="登録番号154", price=800, price_text="800万円", built="1932年ごろ（昭和7年頃）", year=1932,
      fa=96.68, la=481.20, cond=2, cnote="多少の補修が要る（掲載による）", structure="木造2階建て", rooms="8DK（和8・6・6・4.5、洋4.5・3、2階和8・3）",
      util="上水道、浄化槽、水洗トイレ（洋式）、プロパンガス、電気の風呂", annex="納屋37.19㎡、駐車3台ほど", access="JR小島駅から歩いて9分、美馬ICから車で10分",
      land_note="", must=["154", "800万円", "昭和7年頃", "481.20", "96.68", "受付中"],
      setting="village", snote="美馬市穴吹町三島の小島。駅まで歩ける", feats=["昭和7年ごろの2階建て", "駅まで歩いて9分", "水回りは使える状態"],
      eye="昭和7年ごろの2階建てで、補修は少しで済む状態。トイレは水洗、浄化槽もある。JR小島駅まで歩いて9分で、車がなくても動ける。納屋つき。"),
 dict(MM, id="tokushima-mima-159", key="159", place="美馬町字谷口", no="登録番号159", price=350, price_text="350万円（売買）／賃貸 月3万円（1階のみ）", built="1926年ごろ（昭和元年頃）", year=1926,
      fa=205.77, la=844.03, cond=2, cnote="補修が要る。賃貸の場合、残置物の整理と補修は借りる人の負担（掲載による）", structure="木造2階建て", rooms="10LDK（1階 和4.5・8・8・8、洋6・6、2階 和4・4、洋6）",
      util="上水道、浄化槽、水洗トイレ（洋式）、プロパンガス", annex="駐車4台ほど、家庭菜園のできる庭", access="阿波半田駅から車で5分、美馬ICから車で7分",
      land_note="賃貸は1階だけで5年更新を想定、将来買いたい人が対象。庭の草刈りを続けられる人に限る（掲載による）", must=["159", "350万円", "3万円", "昭和元年頃", "844.03", "205.77", "受付中"],
      setting="village", snote="美馬市美馬町の谷口。スーパーまで車で2分", feats=["昭和元年ごろの大きな家", "買うことも借りることもできる", "庭石のある庭と菜園"],
      eye="昭和元年ごろの2階建てで、205㎡・10LDKと大きい。350万円で買え、月3万円で1階だけ借りることもできる。借りる場合は、片付けも直しも自分持ちで、いずれ買う人が対象。庭石の並ぶ庭がある。", deal="売買・賃貸"),
 dict(MM, id="tokushima-mima-172", key="172", place="脇町大字脇町", no="登録番号172", price=None, price_text="月7万円（賃貸）", built="130年ほど前（掲載による）", year=1896,
      fa=116.2, la=291.18, cond=1, cnote="補修はほぼ要らない（掲載による）", structure="木造2階建て", rooms="3DK（1階 和6・板の間6・DK10.5、2階 洋18・和6）",
      util="上水道、浄化槽、水洗トイレ（洋式）、プロパンガス", annex="駐車2台ほど", access="穴吹駅から車で7分、脇町ICから車で6分",
      land_note="重要伝統的建造物群保存地区の建物で、外観の変更などに制限がある。元の掲載に「告知事項有」とあるので内容を窓口で聞く。ペット不可。事業に使うなら別に相談", must=["172", "7万円", "130年程度前", "291.18", "116.2", "受付中", "重要伝統的建造物群保存地区"],
      setting="town", snote="美馬市脇町の「うだつの町並み」の中", feats=["うだつの町並みの町家", "130年ほど前の建物", "すぐ住める状態"],
      eye="うだつの町並みにある、130年ほど前の町家。補修はほぼ要らず、月7万円で借りられる。伝建地区なので外まわりは勝手に変えられない。元の掲載に告知事項ありと書かれているので、内容は窓口で聞いてから決めること。", deal="賃貸"),
 dict(MM, id="tokushima-mima-182", key="182", place="脇町大字猪尻", no="登録番号182", price=2750, price_text="2,750万円", built="不明", year=None,
      fa=165.28, la=2107.66, cond=3, cnote="雨漏りが2か所あり、大きな補修が要る（掲載による）", structure="木造2階建て", rooms="9DK（1階 和10・8・6・6・4.5、洋9、2階 和10・洋6・6）",
      util="上水道、浄化槽、トイレ（洋式）、IH", annex="納屋、ガレージ、駐車6台ほど、別に賃貸駐車場18台分ほど", access="穴吹駅から車で6分、脇町ICから車で6分",
      land_note=NOTE_UNK + "。北と西の道が狭くセットバックが要る。賃貸駐車場は今の契約を引き継ぐ（掲載による）", must=["182", "2,750万円", "古民家", "2107.66", "165.28", "受付中"],
      setting="town", snote="美馬市脇町の中心部。小中学校もスーパーも歩ける", feats=["2,100㎡の広い敷地", "脇町の中心部", "賃貸駐車場つき"],
      eye="脇町の真ん中で、2,100㎡の敷地に古民家と納屋、ガレージが建つ。敷地の一部は貸し駐車場になっていて、その契約ごと引き継ぐ形。雨漏りが2か所あり、建物は大きく直す前提で考えること。"),
 dict(MM, id="tokushima-mima-174", key="174", place="穴吹町三島字舞中島", no="登録番号174", price=2380, price_text="2,380万円（農地つき）", built="不明", year=None,
      fa=104.95, la=1196.89, cond=3, cnote="大きな補修が要る。薪の風呂は故障中（掲載による）", structure="木造2階建て", rooms="3DK（1階 和8・6・4.2、DK7.5、2階 板の間7.5・6）、別棟に風呂",
      util="上水道、汲み取り（和式）、プロパンガス、薪の風呂", annex="倉庫66.1㎡、田2,310㎡・畑2,868㎡、駐車2台ほど", access="穴吹駅から車で4分、脇町ICから車で11分",
      land_note=NOTE_UNK + "。田畑を買うには農地法の許可が要るので、農業委員会に確かめる", must=["174", "2,380万円", "古民家", "1196.89", "104.95", "受付中"],
      setting="field", snote="美馬市穴吹町三島の舞中島。吉野川の中洲の農村", feats=["田と畑が5,000㎡つく", "別棟の薪風呂", "吉野川の中洲の村"],
      eye="吉野川の中洲、舞中島の古民家に、田と畑があわせて5,000㎡ほどつく。農業を始めたい人向け。風呂は別棟の薪風呂で、いまは故障中。農地の取得には許可が要るので、先に農業委員会へ。"),
 dict(MM, id="tokushima-mima-144", key="144", place="脇町字井口", no="登録番号144", price=100, price_text="100万円", built="不明", year=None,
      fa=105.78, la=303.49, cond=2, cnote="補修が要る（掲載による）", structure="木造2階建て", rooms="5K（1階 和8・6・6・6、キッチン、2階 和14）",
      util="上水道、浄化槽、水洗トイレ（洋式）、プロパンガス", annex="駐車は軽自動車1台ほど", access="JR小島駅から車で5分、脇町ICから車で9分",
      land_note=NOTE_UNK, must=["144", "100万円", "古民家", "303.49", "105.78", "受付中"],
      setting="village", snote="美馬市脇町の井口。中学校まで歩いて11分", feats=["100万円の古民家", "2階に14畳の和室", "水回りは水洗"],
      eye="100万円の古民家で、1階に和室が4つ、2階に14畳の広間がある。トイレは水洗。駐車は軽1台がやっとなので、車の多い家族は近くの駐車場を探すこと。DIYで手を入れたい人向け。"),
]

CREDIT = {"tk_mima": "美馬市空き家バンク"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        if r["url"].rstrip("/").endswith("/" + key):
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
    st = re.search(r"交渉状況 (\S+)", body)
    assert st and st[1] == "受付中", (q["id"], st and st[1])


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
        rows = pre(q["bank"], q["key"])
        assert len(rows) == 6, (q["id"], len(rows))
        imgs, plans = [], []
        for i, u in rows:
            it = {"url": u, "try": [u.replace("-184x121.", ".")], "caption": ""}
            if i == 5:
                it.update(caption="間取り図（元の掲載）", plan=True)
                plans.append(it)
            else:
                imgs.append(it)
        phs["props"][p["id"]] = {"images": imgs + plans, "credit": "写真：" + CREDIT[q["src"]] + "の物件ページ", "credit_url": r["url"], "geo_q": p["geo_q"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("tokushima", len(P))


if __name__ == "__main__":
    main()
