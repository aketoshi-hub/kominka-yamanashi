"""兵庫県の第2弾：香美町・新温泉町・宍粟市・丹波篠山市の古民家を足す。add_hyogo.py のあとに走らせる。
どれも町・市の公式の空き家バンク（香美町移住定住ガイド、新温泉町 移住定住ナビ、宍粟市の空き家情報、丹波篠山市の classo）。
値は data/raw/banks/hg_*.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
香美町の写真は背景画像で置かれていて取得の本文に出ないので、物件ページから拾った画像の名前をここに書いた。
香美 R8-M-3 は外観写真に「交渉中」の印があるので載せない。
  python3 scripts/add_hyogo2.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "兵庫県"
C = "2026-12-11"
Z = lambda s: unicodedata.normalize("NFKC", s)
KU = "https://kamicho-ijyu.com/cms2/wp-content/uploads/"

KAMI = dict(office="香美町役場 企画課", tel="0796-36-1962", src="hg_kami")
SHIN = dict(office="新温泉町 移住定住の相談窓口", tel="070-8353-3183", src="hg_shinonsen")
SHISO = dict(office="宍粟市 建設部 住宅土地政策課", tel="0790-63-3166", src="hg_shiso")
SASA = dict(office="丹波篠山暮らし案内所（丹波篠山市の移住相談窓口）", tel="079-552-4141", src="hg_sasayama")

P = [
 dict(KAMI, key="R8-O-5", id="hyogo-kami-r8-o-5", muni="香美町", place="小代区城山", deal="売買", price=120, price_text="120万円",
      built="明治31年", year=1898, fa=None, la=292, cond=2, cnote="掲載の補修は「多少の補修必要」",
      util="電気、プロパンガス、風呂（灯油）、上下水道、水洗トイレ", annex="庭、畑、蔵",
      access="小代地域局まで0.4km、小代診療所まで60m", hazard="土砂災害警戒区域（Y区域）又井川Ⅰ（町の掲載による）",
      land_note="建築面積141.52㎡（延床面積の記載はない）", must=["141.52", "292", "1200000", "明治31年", "R8-O-5"],
      setting="village", snote="小代区城山。診療所まで60m",
      feats=["明治31年の家、築128年", "蔵と庭と畑つき", "120万円"],
      eye="明治31年の家に蔵と庭と畑がつく。所有者が月に1度、風を通して草を刈っている。診療所まで60m、小学校と中学校まで1km、小代の地域局まで400m。山あいの暮らしでも用事が歩ける範囲に収まる。補修は多少要る。",
      imgs=[KU + "2026/08/【無害化済】外観東側1.jpeg", KU + "2026/08/【無害化済】外観土蔵2.jpeg", KU + "2026/08/【無害化済】1階玄関土間1.jpeg",
            KU + "2026/08/【無害化済】1階ダイニングキッチン.jpeg", KU + "2026/08/【無害化済】1階和室1.jpeg", KU + "2026/08/【無害化済】1階和室5.jpeg",
            KU + "2026/08/【無害化済】1階風呂3.jpeg", KU + "2026/08/【無害化済】1階洗面所1.jpeg", KU + "2026/08/【無害化済】1階トイレ4.jpeg"],
      plans=[KU + "2026/08/1F.jpg", KU + "2026/08/2F.jpg"]),
 dict(KAMI, key="R7-M-2", id="hyogo-kami-r7-m-2", muni="香美町", place="村岡区川会", deal="売買", price=220, price_text="220万円（賃貸なら月2.5万円、条件あり）",
      built="不明（築100年前後）、平成21年改装", year=None, fa=None, la=382.12, cond=2, cnote="掲載の補修は「多少の補修必要（利用者負担）」",
      util="電気、プロパンガス、上下水道、風呂（灯油）、水洗洋式トイレ", annex="農地",
      access="JR山陰本線 八鹿駅から33.5km", hazard="土砂災害警戒区域 川会（2）Ⅰ、雪崩危険箇所 村岡-Ⅰ-13（町の掲載による）",
      land_note="建築面積128.92㎡（延床面積の記載はない）", must=["128.92", "382.12", "2200000", "25000", "R7-M-2"],
      setting="village", snote="村岡区川会。射添小学校まで0.5km",
      feats=["築100年前後、平成21年に改装", "買うなら220万円、借りるなら月2.5万円", "農地つき"],
      eye="築100年前後の古民家で、平成21年に一部を改装してある。令和7年6月まで人が住んでいた。買えば220万円、借りれば月2.5万円（条件あり、敷金10万円）で、借りる場合はペットも相談できる。小学校まで500m。八鹿駅から33.5km離れた山あいなので、車の暮らしになる。",
      imgs=[KU + "2018/08/IMG_4441.jpg", KU + "2018/08/IMG_4440.jpg", KU + "2025/08/IMG_9125.jpg", KU + "2018/08/IMG_4447.jpg", KU + "2025/08/IMG_9119.jpg",
            KU + "2018/08/IMG_4461.jpg", KU + "2018/08/IMG_4458.jpg", KU + "2025/08/IMG_9123.jpg", KU + "2025/08/IMG_9124.jpg", KU + "2025/08/IMG_9127.jpg",
            KU + "2018/08/IMG_4469.jpg", KU + "2018/08/IMG_4472.jpg"],
      plans=[KU + "2025/08/間取り図1階.jpg", KU + "2025/08/間取り図２階.jpeg"]),
 dict(KAMI, key="R6-M-6", id="hyogo-kami-r6-m-6", muni="香美町", place="村岡区和田", deal="売買", price=100, price_text="100万円",
      built="築100年前後", year=None, fa=None, la=420.91, cond=2, cnote="掲載の補修は「多少の補修必要」",
      util="電気、プロパンガス、上下水道、風呂（灯油）", annex="車庫、庭",
      access="JR香住駅まで16km", hazard="想定最大規模降雨による浸水想定0.5〜3.0m未満の区域（町の掲載による）",
      land_note="相続に時間がかかる可能性があり、引き渡しの時期は未定（町の掲載による）", must=["420.91", "1000000", "R6-M-6"],
      setting="village", snote="村岡区和田。コンビニまで0.3km",
      feats=["築100年前後の古民家", "コンビニ0.3km、小学校0.4km", "100万円"],
      eye="築100年前後の古民家が100万円。コンビニまで300m、小学校まで400m、郵便局まで300mと、村岡の中では用事が近い。13年空いているが、月に2回ほど換気と掃除がされている。相続の手続きに時間がかかるかもしれず、引き渡しの時期はまだ決まっていない。急いで住む家を探している人には向かない。",
      imgs=[KU + "2024/12/外観正面_2.jpg", KU + "2024/12/IMG_8321.jpg", KU + "2024/12/IMG_8248.jpg", KU + "2024/12/IMG_8289.jpg", KU + "2024/12/IMG_8282_2.jpg",
            KU + "2024/12/IMG_8270.jpg", KU + "2024/12/IMG_8267.jpg", KU + "2024/12/IMG_8295.jpg", KU + "2024/12/IMG_8302.jpg", KU + "2024/12/IMG_8307.jpg",
            KU + "2024/12/IMG_8253.jpg", KU + "2024/12/IMG_8258.jpg"],
      plans=[KU + "2024/12/間取り図１階.jpg", KU + "2024/12/間取り図２階.jpg"]),
 dict(SHIN, key="A-88", id="hyogo-shinonsen-a-88", muni="新温泉町", place="千原", deal="売買", price=980, price_text="980万円（金額交渉可）",
      built="1918年（大正7年）", year=1918, fa=247.60, la=911.31, cond=2, cnote="掲載の補修改修は「必要あり」",
      util="電気、上下水道、風呂（電気）、水洗洋式トイレ", annex="蔵、畑、車庫",
      access="千原バス停まで300m（徒歩5分）、山陰本線 浜坂駅まで9.7km", hazard="資料に記載なし。地図で確認",
      land_note="1階167.60㎡、2階80.00㎡", must=["247.60", "911.31", "980万円", "1918年", "167.60", "A-88"],
      setting="village", snote="八田エリアの千原。国道9号から西に300m",
      feats=["大正7年の木造2階建て、延床247㎡", "蔵と畑と車庫つき", "980万円（交渉可）"],
      eye="1918年（大正7年）の木造2階建てで、延床は247㎡。蔵と畑と車庫がつき、敷地は911㎡ある。国道9号から300m入った場所で、バス停まで歩いて5分。値下げをしたうえで、まだ交渉できると町が書いている。間取り図は町がイメージとして作ったもので、現状と違うことがある。",
      plan_rule="last"),
 dict(SHIN, key="A-3", id="hyogo-shinonsen-a-3", muni="新温泉町", place="井土", deal="売買", price=280, price_text="280万円",
      built="1929年（昭和4年）", year=1929, fa=312, la=1237, cond=2, cnote="掲載の補修改修は「必要あり」",
      util="プロパンガス、電気、上下水道、風呂（電気）、水洗トイレ", annex="倉庫2棟、蔵3棟、農地、庭",
      access="井土バス停まで50m（徒歩1分）、山陰本線 浜坂駅まで7.5km", hazard="資料に記載なし。地図で確認",
      land_note="正面に2台分の駐車スペース。家具が多数残っている", must=["312", "1237", "280万円", "1929年", "A-3"],
      setting="village", snote="温泉エリアの井土。バス停まで50m",
      feats=["昭和4年の9DK、延床312㎡", "倉庫2棟と蔵3棟", "280万円"],
      eye="1929年（昭和4年）の9DKで、延床312㎡に倉庫2棟と蔵3棟がつく。町はギャラリーや音楽ライブの会場にも使えると書いている。2005年から空き家で、家具が多く残っている。片付けの段取りを最初に組むこと。",
      plan_rule="named:A32-.jpg"),
 dict(SHISO, key="C‐67", id="hyogo-shiso-c-67", muni="宍粟市", place="千種町西山", deal="売買", price=220, price_text="220万円",
      built="大正15年", year=1926, fa=131.79, la=607.87, cond=2, cnote="掲載の状態は「多少補修必要」", structure="木造瓦葺2階建て",
      util="上下水道 接続済み", annex="農地（畑318㎡、田2,294㎡）、山林、倉庫、蔵",
      access="", hazard="資料に記載なし。地図で確認", land_note="", must=["131.79", "607.87", "220万円", "大正15年", "2294"],
      setting="woods", snote="千種町西山。宍粟の北の山あい",
      feats=["大正15年の木造瓦葺2階建て", "田畑と山林、倉庫と蔵つき", "220万円"],
      eye="大正15年の9DKで、田2,294㎡と畑318㎡、山林、倉庫、蔵が一緒についてくる。上下水道はつながっている。補修は多少。市が内覧動画を出しているので、見学の前に一度見ておくと話が早い。",
      plan_rule="png"),
 dict(SHISO, key="C‐66", id="hyogo-shiso-c-66", muni="宍粟市", place="千種町下河野", deal="売買", price=98, price_text="98万円",
      built="昭和10年", year=1935, fa=91.73, la=525.88, cond=3, cnote="掲載の状態は「大幅補修必要」", structure="木造草葺（亜鉛メッキ鋼板囲い）平家建て",
      util="上下水道 接続済み", annex="農地（田3,947㎡、畑909㎡）、山林、倉庫、蔵",
      access="", hazard="資料に記載なし。地図で確認", land_note="", must=["91.73", "525.88", "98万円", "昭和10年", "3947"],
      setting="woods", snote="千種町下河野。宍粟の北の山あい",
      feats=["昭和10年の草葺き屋根の平屋", "屋根は鋼板で囲ってある", "田畑と蔵つき、98万円"],
      eye="昭和10年の平屋で、屋根は草葺きを亜鉛メッキの鋼板で囲ってある。中の茅を残すか下ろすかで、改修の額が大きく変わる。田3,947㎡と畑909㎡、山林、倉庫、蔵がついて98万円。補修は大幅に要る。",
      plan_rule="png"),
 dict(SASA, key="g1359u", id="hyogo-sasayama-g1359u", muni="丹波篠山市", place="福住地区", deal="売買", price=480, price_text="480万円",
      built="1926年（大正15年）", year=1926, fa=96.68, la=317.35, cond=2, cnote="補修の記載なし。見学で確かめる", structure="木造瓦葺平屋建",
      util="プロパンガス、上水道、下水道（接続済）、電気", annex="物置2棟（3.3㎡、19.83㎡）",
      access="JR福知山線 篠山口駅から約21km", hazard="資料に記載なし。地図で確認",
      land_note="不動産業者の物件（市の空き家バンクに協力）。問い合わせると業者の連絡先を教えてもらえる", must=["96.68", "317.35", "480万円", "1926年"],
      setting="village", snote="丹波篠山の東、福住地区",
      feats=["1926年の木造瓦葺の平屋", "物置2棟つき", "480万円"],
      eye="1926年（大正15年）の平屋で、延床97㎡。福住は丹波篠山の東の端、京都へ抜ける街道沿いの地区。下水はつながっている。市の空き家バンクに協力する不動産業者の物件なので、内覧の段取りは業者とすることになる。",
      plan_rule="sasayama"),
]


def raw(src, key):
    d = json.loads((RAW / f"{src}.json").read_text(encoding="utf-8"))
    for r in d["details"]:
        if key in r["title"] or key in r["url"]:
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "") in bz, (q["id"], m)
    for k in ("fa", "la"):
        if q.get(k):
            assert f'{q[k]:.2f}'.rstrip("0").rstrip(".") in bz, (q["id"], k)


def images(q, r):
    if q.get("imgs"):
        return [{"url": u, "caption": ""} for u in q["imgs"]] + [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in q["plans"]], None
    ims = [u for u in r["imgs"] if "/uploads/" in u or "/material/" in u]
    ims = [u for u in dict.fromkeys(u.split("?")[0] for u in ims) if not re.search(r"map|tel_image|area/|bukken_foot|gururi|ae0e8cbc|d04f977c|40919b4a|86f5bb1f", u)]
    rule, plan = q["plan_rule"], []
    if rule == "png":
        plan = [u for u in ims if u.endswith(".png")]
    elif rule.startswith("named:"):
        plan = [u for u in ims if u.endswith(rule[6:])]
    elif rule == "last":
        plan = ims[-1:]
    photos = [u for u in ims if u not in plan][:12]
    # 丹波篠山の classo は画像配信（exactdn）から取れないので、元のサイトの同じ画像を使う
    photos = [u.replace("https://e5i5cnt35ze.exactdn.com/", "https://classo.jp/") for u in photos]
    out = [{"url": u, "caption": ""} for u in photos] + [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in plan]
    pages = [h for _, h in r.get("links", []) if h.endswith(".pdf")] if rule == "sasayama" else None
    return out, pages


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    credit = {"hg_kami": "香美町移住定住ガイド（香美町）", "hg_shinonsen": "新温泉町 移住定住ナビ（新温泉町）", "hg_shiso": "宍粟市の空き家情報（宍粟市）", "hg_sasayama": "丹波篠山市の住まい情報 classo（丹波篠山市）"}
    for q in P:
        r = raw(q["src"], q["key"])
        check(q, r["body"])
        no = Z(q["key"]).replace("‐", "-").upper()
        p = {"id": q["id"], "pref": PREF, "muni": q["muni"], "place": q["place"], "geo_q": PREF + q["muni"] + re.sub(r"地区$", "", q["place"]), "src": q["src"], "src_no": no,
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q.get("structure", "木造"), "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": "",
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"], "hazard": q["hazard"],
             "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        imgs, pages = images(q, r)
        ph = {"images": imgs, "credit": "写真：" + credit[q["src"]] + "の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}
        if pages:
            ph["plan_pages"] = pages
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("hyogo2", len(P))


if __name__ == "__main__":
    main()
