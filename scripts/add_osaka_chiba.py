"""大阪府（八尾市）と千葉県（鴨川市・南房総市・長南町）の古民家を properties.json と photo_sources.json に足す。
data/raw/banks/{osaka,kamogawa,minamiboso,chonan}.json（collect_banks.py）の元資料の文字を写した。見立ては手で書いた。
大阪府は府の「大阪版・空家バンク」28市町村を見て、戦前の家は八尾市の1件だけ（2026-12-10）。
  python3 scripts/add_osaka_chiba.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
C = "2026-12-10"
U = "https://www.town.chonan.chiba.jp/wp-content/uploads/"
# 長南町は物件ごとに「物件間取り」の別PDFがある（一覧表で詳細情報PDFの下にリンク）
PLAN_PAGES = {
    "chiba-chonan-80": [U + "2026/05/32a7072aa1c8c2a5091a6b7478302ffd.pdf"],
    "chiba-chonan-82": [U + "2026/03/ca50d08413ef0ee619806303daf594af.pdf", U + "2026/03/5d9600d5d8b230a4ff6171c6f43600d5.pdf"],
}
B = dict(roof="", hazard="資料で確認", beams="", land_note="", law="", checked=C, access="")
P = [
 dict(B, id="osaka-yao-1-005", pref="大阪府", muni="八尾市", place="市内", geo_q="大阪府八尾市", src="osaka_yao", src_no="空家等番号1-005",
      url="https://www.city.yao.osaka.jp/_res/projects/default_project/_page_/001/023/130/1-005.pdf",
      office="八尾市 建築部 住宅政策課", tel="072-924-3783", deal="売買", price=500, price_text="500万円程度（応相談）",
      built="昭和7年（一部増築あり）", year=1932, structure="木造瓦葺二階建", roof="瓦葺き", floors="2階建て", floor_area=91, land_area=None,
      rooms="4DK", annex="", cond=1, cond_note="即居住可（登録台帳の記載）", features=["昭和7年の2階建て、中庭と掘炬燵のある和室", "都市ガス・上下水道", "500万円程度"],
      setting="town", setting_note="大阪の東の住宅都市、八尾市", utilities="電気・都市ガス・上水道・下水道、トイレは水洗（洋式）",
      loc_note="元の資料に所在地の記載がないため、地図の点は八尾市の中心です。場所は窓口で確かめてください。",
      eye="大阪府の空家バンク28市町村のうち、戦前の家はこの1件だけだった。昭和7年の2階建てで、間取り図には中庭と床の間、掘炬燵のある和室が描かれている。すぐ住める状態と書かれ、都市ガスも下水も来ている。大阪の街なかで戦前の家に暮らしたい人には、めったにない出物。",
      ease=4, ease_note="すぐ住める", pdf=True),
 dict(B, id="chiba-kamogawa-32313", pref="千葉県", muni="鴨川市", place="大幡", geo_q="千葉県鴨川市大幡", src="chiba_kamogawa", src_no="ページID 0032313",
      url="https://www.city.kamogawa.lg.jp/site/iju/32313.html", office="東和不動産株式会社（鴨川市空き家バンク協力会員）", tel="04-7093-0577",
      deal="売買", price=2780, price_text="2,780万円", built="昭和26年", year=1951, structure="木造瓦葺き2階建", roof="瓦葺き", floors="2階建て",
      floor_area=228.09, land_area=1682.22, rooms="7LDK", annex="大型倉庫（214.87㎡）、作業場、農地、山林", cond=0, cond_note="家財等は片付いていない（登録の記載）",
      features=["昔ながらの大百姓家、7LDK", "大型倉庫・作業場・農地・山林つき", "大山千枚田まで約2km"], setting="field", setting_note="鴨川の山あい、大山千枚田に近い大幡",
      utilities="公営水道、プロパンガス、トイレは簡易水洗（汲み取り）",
      eye="昭和26年に建った、昔ながらの大百姓家。延床228㎡の母屋に、214㎡の大型倉庫と作業場、農地と山林がつく。日本の棚田百選の大山千枚田まで約2km。2,780万円は高いが、農業や加工場まで含めた拠点として見る物件だ。家財の片付けはまだ。",
      ease=3, ease_note="家財の片付けから"),
 dict(B, id="chiba-kamogawa-29283", pref="千葉県", muni="鴨川市", place="天津", geo_q="千葉県鴨川市天津", src="chiba_kamogawa", src_no="ページID 0029283",
      url="https://www.city.kamogawa.lg.jp/site/iju/29283.html", office="吉田屋サービス株式会社（鴨川市空き家バンク協力会員）", tel="04-7092-1101",
      deal="賃貸", price=None, price_text="賃貸（賃料は担当の不動産会社に確認）", built="不明（掲載では築150年）", year=None, structure="木造草ふき平屋建", roof="茅葺き",
      floors="平屋", floor_area=113.05, land_area=452.89, rooms="3DK", annex="倉庫", cond=0, cond_note="補修とDIYは借主の負担。家具付き（登録の記載）",
      features=["草ぶき（茅葺き）の平屋", "借りてDIYできる", "家具とエアコン2台つき"], setting="woods", setting_note="鴨川市天津、安房天津駅から約2kmの山奥",
      utilities="山水、トイレは汲み取り",
      eye="築150年と紹介されている、草ぶき屋根の平屋を借りられる。補修もDIYも借りる側の負担で、つまり自分の手で直していい家だ。水は山水。茅葺きの家に暮らしてみたい人が、買う前に試せる貴重な一軒。",
      ease=3, ease_note="DIY可の賃貸"),
 dict(B, id="chiba-minamiboso-152", pref="千葉県", muni="南房総市", place="白浜町滝口", geo_q="千葉県南房総市白浜町滝口", src="chiba_minamiboso", src_no="No152",
      url="https://www.minamibosocity-iju.jp/vacant/4138/", office="南房総市 建設環境部建設課", tel="0470-33-1101", deal="売買", price=500, price_text="500万円",
      built="昭和21年", year=1946, structure="木造・瓦葺・平屋建", roof="瓦葺き", floors="平屋", floor_area=72.72, land_area=148.76, rooms="4DK", annex="物置",
      cond=2, cond_note="多少の補修が必要（買主負担、登録の記載）", features=["昭和21年の瓦葺き平屋", "大きな倉庫つき", "房総半島の南端、白浜の海の町"],
      setting="town", setting_note="南房総市白浜町、房総半島の南端の海の町", utilities="井戸、プロパンガス、浄化槽、トイレは水洗（洋式）",
      eye="房総半島の南端、白浜の町に建つ昭和21年の瓦葺き平屋。延床72㎡と小さく、大きな倉庫がつく。水は井戸。補修は多少要り、買う側の負担。海の近くで小さな古い家を直して暮らしたい人に。",
      ease=3, ease_note="小さな平屋"),
 dict(B, id="chiba-chonan-80", list_url="https://www.town.chonan.chiba.jp/kurashi/jutaku/akiya/13138/", pref="千葉県", muni="長南町", place="水沼", geo_q="千葉県長生郡長南町水沼", src="chiba_chonan", src_no="物件番号80",
      url="https://www.town.chonan.chiba.jp/wp-content/uploads/2022/04/e0af721f5de3e16bee0db2086dc94627.pdf", office="長南町 企画財政課", tel="0475-46-2113",
      deal="売買", price=300, price_text="300万円", built="不明（古民家として掲載）", year=None, structure="木造平屋建て", floors="平屋", floor_area=112.39, land_area=1050.12,
      rooms="", annex="離れ（2階建て）、倉庫、農地", cond=0, cond_note="登録に傷みの記載なし", hazard="敷地の一部と建物の全部が浸水想定区域（登録の記載）",
      features=["古民家の平屋と2階建ての離れ", "敷地1,050㎡、果樹のある庭", "農地を含む取引、300万円"], setting="field", setting_note="長南町水沼、上総鶴舞駅から車で15分",
      utilities="公共水道、町営ガス、下水は汲み取り",
      eye="古民家の平屋に、2階建ての離れと倉庫がつく。1,000㎡を超える敷地の庭には果物のなる木がある。農地も含めた取引で300万円。建物は浸水想定区域に入るので、水害の履歴は役場で確かめたい。",
      ease=3, ease_note="浸水想定区域の確認", pdf=True),
 dict(B, id="chiba-chonan-82", list_url="https://www.town.chonan.chiba.jp/kurashi/jutaku/akiya/13138/", pref="千葉県", muni="長南町", place="岩川", geo_q="千葉県長生郡長南町岩川", src="chiba_chonan", src_no="物件番号82",
      url="https://www.town.chonan.chiba.jp/wp-content/uploads/2026/05/39239bd1ab04d910fe34e2ddcdf2dfbe.pdf", office="長南町 企画財政課", tel="0475-46-2113",
      deal="売買", price=800, price_text="800万円", built="不明（古民家として掲載）", year=None, structure="木造平屋建て", floors="平屋", floor_area=152.25, land_area=2119.25,
      rooms="", annex="離れ兼倉庫、車庫、周辺の農地", cond=1, cond_note="大規模な増改築済み（登録の記載）", hazard="土地・建物の一部が浸水想定区域（3.0m未満、登録の記載）",
      features=["大規模に増改築した古民家", "天井の高い離れ兼倉庫", "圏央道の茂原長南ICから車で7分"], setting="field", setting_note="長南町岩川、茂原駅から車で15分",
      utilities="公共水道、町営ガス、浄化槽",
      eye="大規模に増改築された古民家で、敷地は2,000㎡を超える。離れを兼ねた倉庫は天井が高く使いやすいと書かれている。圏央道のICから7分で、東京方面へも出やすい。周辺の農地も含めた取引。浸水想定区域に一部かかる。",
      ease=4, ease_note="増改築済み", pdf=True),
]


def images(pid):
    """鴨川市は物件の写真（番号の大きい画像）だけ、南房総市は重複を除き平面図に印"""
    import re
    raw = {"chiba-kamogawa-32313": ("kamogawa", "32313"), "chiba-kamogawa-29283": ("kamogawa", "29283"), "chiba-minamiboso-152": ("minamiboso", "4138")}
    if pid not in raw:
        return []
    n, u = raw[pid]
    rec = next(x for x in json.loads((ROOT / "data" / "raw" / "banks" / f"{n}.json").read_text(encoding="utf-8"))["details"] if u in x["url"])
    out = []
    for i in rec.get("imgs", []):
        m = re.search(r"/uploaded/image/(\d+)\.", i)
        if n == "kamogawa" and not (m and int(m.group(1)) >= 15000):
            continue
        if n == "minamiboso" and "/uploads/" not in i:
            continue
        if i not in [o["url"] for o in out]:
            out.append({"url": i, "caption": "間取り図" if "平面図" in i else "", **({"plan": True} if "平面図" in i else {})})
    return out


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    ids = {p["id"] for p in P}
    old = {p["id"]: p for p in allp if p["id"] in ids}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        p = {k: v for k, v in q.items() if k != "pdf"}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        src_name = {"osaka_yao": "八尾市空き家バンク", "chiba_kamogawa": "鴨川市空き家バンク", "chiba_minamiboso": "南房総市空き家バンク", "chiba_chonan": "長南町空き家バンク"}[p["src"]]
        e = {"credit": f"写真：{src_name}の物件情報", "credit_url": p["url"], "geo_q": p["geo_q"]}
        if q.get("pdf"):
            e["pdf"] = p["url"]
            if p["id"] in PLAN_PAGES:
                e["plan_pages"] = PLAN_PAGES[p["id"]]
        else:
            e["images"] = images(p["id"])
        phs["props"][p["id"]] = e
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("osaka/chiba", len(P))


if __name__ == "__main__":
    main()
