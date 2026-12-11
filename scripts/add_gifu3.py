"""岐阜県の第3弾：恵那市（グッドローカルえな 空き家バンク、数字は物件ごとの登録カードPDF）と揖斐川町（空き家バンク登録台帳PDF）。
数字は data/raw/banks/gf_ena_pdf.json / gf_ibigawa.json のPDFの文字にあるものだけを使い、check() で確かめる。
add_gifu.py・add_gifu2.py のあとに走らせる。
  python3 scripts/add_gifu3.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "岐阜県"
C = "2026-12-11"
Z = lambda s: unicodedata.normalize("NFKC", s)
ENA = "https://kurashi.enalifebizsupport.jp/akiyabank/"
ENA_OFFICE, ENA_TEL = "恵那市役所 移住定住推進室（恵那暮らしサポートセンター）", "0573-26-2111"

# 恵那市：ページ、PDF、物件番号、町、見立て
ITEMS = [
 dict(id="gifu-ena-904", muni="恵那市", place="岩村町", page=ENA + "24223/", pdf="https://kurashi.enalifebizsupport.jp/wp-content/uploads/2025/10/85dd60a0424826b952a15d34eac18744.pdf",
      no="904", src="gf_ena", price=250, built="昭和元年（1926年）", year=1926, fa=205.10, la=556.35, rooms="10DK（1階 台所・洋室7.5帖・和室8帖×4・6帖、2階 和室6帖×3・8帖）",
      annex="離れ（写真なし）、道路向かいの車庫", land_note="車庫の宅地1筆76.05㎡、畑2筆457㎡、原野1筆20㎡が付属", utilities="電気 引込済み、プロパンガス、上水道、下水道（水洗に一部切り替え済み）",
      access="明知鉄道 極楽駅 1.6km、デマンドバス停 0.2km", hazard="土砂災害警戒区域の指定なし、洪水想定 〜0.5m（掲載）",
      setting="village", snote="岩村町の北東、山岡町境に近い田んぼの中", cond=2, cnote="家財の片付け前。補修の程度は見学で",
      feats=["昭和元年、木造2階建て10DK", "タイル張りの昭和の風呂と手洗い", "畑・原野・車庫つきで250万円"],
      eye="昭和元年に建った木造2階建ての10DKが、田んぼに囲まれて建つ。タイル張りの風呂と手洗いに昭和の手仕事が残る。下水道が来ていて、水洗に一部切り替わっている。離れ、道の向かいの車庫、畑と原野が一緒に売られる。城下町の岩村まで車ですぐ。家財は買い手が決まってから元の所有者が片付ける。"),
 dict(id="gifu-ena-882", muni="恵那市", place="上矢作町", page=ENA + "882/", pdf="https://kurashi.enalifebizsupport.jp/wp-content/uploads/2024/11/6dc8e65073eadc8c5440f0e5cd9dd875-1.pdf",
      no="882", src="gf_ena", price=150, built="大正15年（1926年）", year=1926, fa=254.42, la=272.63, rooms="2階建て9部屋（1階 和室6帖×2・8帖×2・洋室6帖・旧台所土間、2階 和室6帖・8帖×2・洋室6帖）",
      annex="", land_note="畑1筆122㎡", utilities="電気 引込済み、上水道（井戸あり）、トイレ 汲み取り（下水道分担金は支払い済み、水洗化工事で接続できる）",
      access="バス停 0.3km、明知鉄道 岩村駅 13.3km", hazard="土砂災害警戒区域（イエローゾーン）と掲載",
      setting="village", snote="上矢作の中心から長野県方面へ1.4km、南向きの傾斜地", cond=2, cnote="1階の金属屋根に錆止め、台所の床の一部にふわつき",
      feats=["大正15年、9部屋の大きな古民家", "南向きの傾斜地で日当たりがいい", "150万円、下水道分担金は支払い済み"],
      eye="大正15年の2階建てで、9部屋ある。南向きの斜面に建ち、日がよく入る。トイレは汲み取りのままだが下水道の分担金は払ってあるので、水洗の工事をすればすぐ下水につなげる。1階の金属屋根は錆止めが要り、台所の床が少しふわつく。2階の瓦屋根は確認できていないと正直に書いてあるので、見学で上がって見ること。"),
 dict(id="gifu-ena-859", muni="恵那市", place="上矢作町", page=ENA + "859/", pdf="https://kurashi.enalifebizsupport.jp/wp-content/uploads/2024/09/4583de822efbd4e1aeec59c23ccabc4e.pdf",
      no="859", src="gf_ena", price=100, built="大正15年（1926年）", year=1926, fa=160.83, la=400.62, rooms="母屋は平屋（DK14帖、和室6帖×3・8帖×3、上がりの間10.5帖、納戸・物置、小屋裏2間）",
      annex="土蔵（2階建て39.74㎡）、鉄骨造倉庫25.5㎡、離れ（2階建て55.76㎡）", land_note="田234㎡、畑11㎡", utilities="電気 引込済み、上水道、太陽熱温水器、離れは汲み取りトイレ",
      access="バス停 0.3km、明知鉄道 岩村駅 11.2km", hazard="土砂災害警戒区域（イエロー、一部レッドゾーン）と掲載",
      setting="village", snote="上矢作の中心に近く、南に上村川を望む", cond=3, cnote="DK付近の天井が抜け落ちて仮補修、床の一部に傷み",
      feats=["大正15年の母屋に土蔵・離れ・倉庫", "南に上村川を望む", "4棟で100万円"],
      eye="大正15年の瓦葺き平屋の母屋に、2階建ての土蔵、離れ、倉庫がついて4棟で100万円。瓦は葺き直してあってきれいだが、DKのあたりの天井が抜け落ちて仮の補修をしている。玄関は車の入れない旧道側にあり、ふだんは車道側の勝手口から出入りしている。レッドゾーンが一部かかるので、どの棟がかかるかを市で確かめること。"),
 dict(id="gifu-ibigawa-114", muni="揖斐川町", place="西津汲", page="https://www.town.ibigawa.lg.jp/page/1667.html", pdf="https://www.town.ibigawa.lg.jp/uploaded/attachment/7496.pdf",
      no="114", src="gf_ibigawa", price=200, built="固定資産税台帳では明治元年、実際は昭和6年（1931年）ごろ", year=1931, fa=233, la=1377.77, rooms="和室8畳×6・10畳・6畳×2・4.5畳、台所8畳（1階134㎡、2階99㎡）",
      annex="蔵、離れ、車庫3台", land_note="", utilities="電気 引込済み、プロパンガス、上水道、浄化槽、風呂 灯油、トイレ 水洗（洋式）",
      access="バス停 0.3km、町役場（久瀬振興事務所）0.3km、駅 13km", hazard="資料に記載なし。地図で確認",
      setting="village", snote="揖斐川の上流、久瀬の西津汲。役場の支所まで約300m", cond=2, cnote="多少の補修が必要と掲載",
      feats=["床の間の続く和室の多い2階建て", "蔵と離れ、車庫3台", "200万円（応相談）"],
      eye="固定資産税の台帳では明治元年だが、実際は昭和6年ごろの建物だと町が書いている。1階134㎡、2階99㎡に、床の間のある8畳間が並ぶ。浄化槽と水洗の洋式トイレはあり、補修は多少。蔵と離れ、車庫3台分がある。半年に一度は所有者が手入れに来ている家。"),
]
OFFICE = {"gf_ena": (ENA_OFFICE, ENA_TEL), "gf_ibigawa": ("揖斐川町役場 建設課（空家対策室）", "")}
CREDIT = {"gf_ena": "写真：恵那市空き家バンク（グッドローカルえな）の物件ページ", "gf_ibigawa": "写真・間取り：揖斐川町空き家バンクの登録台帳"}


def body_of(name, url):
    d = json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))
    return Z(re.sub(r"\s+", " ", next(x["body"] for x in d["details"] if x["url"] == url)))


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {it["id"] for it in ITEMS}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for it in ITEMS:
        raw = "gf_ena_pdf" if it["src"] == "gf_ena" else "gf_ibigawa"
        b = body_of(raw, it["pdf"]).replace(",", "")
        for v in (it["fa"], it["la"]):
            s = f"{v:.2f}".rstrip("0").rstrip(".")
            assert s in b or (it["id"] == "gifu-ibigawa-114" and v == 233 and "1階 134 m2" in b and "2階 99 m2" in b), (it["id"], v)
        assert f"{it['price']}万円" in b.replace(" ", "") or f"{it['price']} 万円" in b, (it["id"], "price")
        assert it["no"] in b, (it["id"], "no")
        office, tel = OFFICE[it["src"]]
        p = {"id": it["id"], "pref": PREF, "muni": it["muni"], "place": it["place"], "geo_q": f"岐阜県{'' if it['muni'] == '恵那市' else '揖斐郡'}{it['muni']}{it['place']}",
             "src": it["src"], "src_no": f"No.{it['no']}", "url": it["pdf"] if it["src"] == "gf_ibigawa" else it["page"], "office": office, "tel": tel, "deal": "売買", "price": it["price"], "price_text": f"{it['price']}万円",
             "built": it["built"], "year": it["year"], "structure": "木造", "roof": "", "floors": "", "floor_area": it["fa"], "land_area": it["la"], "rooms": it["rooms"],
             "annex": it["annex"], "cond": it["cond"], "cond_note": it["cnote"], "utilities": it["utilities"], "setting": it["setting"], "setting_note": it["snote"],
             "features": it["feats"], "eye": it["eye"], "ease": {3: 1, 2: 2, 1: 3}[it["cond"]], "ease_note": it["cnote"], "access": it["access"], "hazard": it["hazard"],
             "beams": "", "land_note": it["land_note"], "law": "", "checked": C}
        if it["src"] == "gf_ibigawa":
            p["list_url"] = it["page"]
        else:
            p["pdf"] = it["pdf"]  # 数字は登録カードPDFにある（照合はPDFで）
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if it["src"] == "gf_ena":
            d = json.loads((RAW / "gf_ena.json").read_text(encoding="utf-8"))
            rec = next(x for x in d["details"] if x["url"] == it["page"])
            ims = [u for u in dict.fromkeys(rec["imgs"]) if "/wp-content/uploads/20" in u][:12]
            phs["props"][p["id"]] = {"images": [{"url": u, "caption": ""} for u in ims], "credit": CREDIT[it["src"]], "credit_url": p["url"], "geo_q": p["geo_q"]}
        else:
            phs["props"][p["id"]] = {"pdf": it["pdf"], "plan_pages": [it["pdf"]], "credit": CREDIT[it["src"]], "credit_url": it["pdf"], "geo_q": p["geo_q"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("gifu3", len(ITEMS))


if __name__ == "__main__":
    main()
