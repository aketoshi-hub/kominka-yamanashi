"""大分県・宮崎県の古民家を足す（12/28 の毎日2県）。
大分：県のまとめは市町へのリンクだけなので市のバンクを直接。杵築市（oi_kitsuki、recruit.php/1、状態は画像 estate_status1=交渉中・3=成約で、札のない物件だけ）、
  国東市（oi_kunisaki、物件ページに間取り画像）。臼杵424（昭和11年）は一覧で交渉中、豊後高田は 403 で読めず。
宮崎：県の iju.pref.miyazaki.lg.jp/housebank は開けないので町のバンクを直接。国富町（mz_kunitomi、えがおくにとみ）、川南町（mz_kawaminami、川南合衆国）。
  国富の大正・明治の家（040・029・028・022）は間取りの掲載がなく外した。木城（写真1枚・間取りなし）、五ヶ瀬025（1階が鉄骨造）も外した。
値は data/raw/banks/*.json の本文から手で写し、check() で確かめる。写真は data/raw/preview/*.txt の順。
  python3 scripts/add_oita_miyazaki.py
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
C = "2026-12-28"
Z = lambda s: unicodedata.normalize("NFKC", s)

KIT = dict(pref="大分県", muni="杵築市", gun="", src="oi_kitsuki", office="杵築市 空き家バンク（移住・定住の窓口）", tel="0978-62-3131", structure="木造")

P = [
 dict(KIT, id="oita-kitsuki-507", key="373", place="大田波多方", no="507", deal="売買・賃貸", price=300, price_text="300万円（応相談）。賃貸なら月2万5千円（応相談）",
      built="築約150年（掲載による）", year=1876, fa=170.24, la=842.69, rooms="5K以上", util="井戸（ボーリング）、汲み取り、太陽熱温水器と灯油ボイラー",
      cond=1, cnote="そのまま住める。キッチンはリフォーム済み（掲載による）", annex="駐車4台", access="大田小学校まで2.7km、中山香駅まで11.6km",
      hazard="資料に記載なし。地図で確認", land_note="田3,961㎡・畑668㎡・山林36,656㎡を付けるかは相談（金額が変わる場合あり）。家財は残すか処分か大家と相談（掲載による）",
      setting="village", snote="杵築市大田。山あいの農村", feats=["築約150年の平屋", "買っても借りてもいい", "田畑と山林も相談できる"],
      eye="築約150年の平屋で、キッチンは直してあり、そのまま住める。300万円で買うことも、月2万5千円で借りることもできる。田畑と広い山林を一緒に持つかどうかも相談で決められる。",
      must=["507", "300万円", "170.24", "842.69", "築約150年"]),
 dict(KIT, id="oita-kitsuki-506", key="372", place="大田永松", no="506", deal="賃貸", price=None, price_text="月2万円（賃貸、応相談）",
      built="築約100年（掲載による）", year=1926, fa=180.15, la=498.40, rooms="5K以上", util="上水道、下水道・水洗トイレ、ガス給湯",
      cond=2, cnote="多少の改修が要る。改修費と家財の処分費は借主負担（掲載による）", annex="納屋（使えるか不明）、駐車2台", access="大田小学校まで4.6km、中山香駅まで14.0km",
      hazard="土砂災害警戒区域（掲載による）", land_note="改修費用・家財処分費用は借主負担（掲載による）",
      setting="village", snote="杵築市大田。朝日が見える高台", feats=["築約100年の平屋", "月2万円", "水洗トイレ"],
      eye="築約100年の平屋を月2万円で借りられる。見晴らしがよく、朝日が見える。トイレは水洗。手を入れる分は自分持ちなので、直しながら住みたい人に。",
      must=["506", "20000円", "180.15", "498.40", "築約100年"]),
 dict(KIT, id="oita-kitsuki-315", key="192", place="大田波多方", no="315", deal="売買", price=200, price_text="200万円",
      built="築約160年（掲載による）", year=1866, fa=None, la=671, rooms="5K以上", util="井戸、汲み取り（簡易水洗）、灯油の風呂",
      cond=3, cnote="大規模な改修が要る。床をはがした部屋がある（掲載・写真による）", annex="井戸小屋、納屋、駐車3台", access="大田小学校まで3.4km、市役所大田庁舎まで3.3km",
      hazard="資料に記載なし。地図で確認", land_note="設備の修繕や改修は入居者が行う（掲載による）。田・畑あり",
      setting="village", snote="杵築市大田。日当たりのよい山間部", feats=["築約160年の平屋", "大きな土間", "200万円"],
      eye="築約160年、幕末ごろの平屋が200万円。家の半分近くを大きな土間が占める。床は一部はがれていて、骨組みからやり直す覚悟がいる。そのぶん間取りは自由に描ける。",
      must=["315", "200万円", "671", "築約160年"]),
 dict(KIT, id="oita-kitsuki-449", key="316", place="山香町野原", no="449", deal="賃貸", price=None, price_text="月2万9千円（賃貸）",
      built="約100年（掲載による）", year=1926, fa=97.52, la=300, rooms="5K以上", util="上水道、合併浄化槽・水洗トイレ、台所はガス、風呂は電気温水器（使えるか不明）",
      cond=2, cnote="ときどき雨漏りする所と床の傷みがある。台所・廊下の床、脱衣所の天井などに改修が要る（借主負担）（掲載による）", annex="家庭菜園のスペース", access="中山香駅まで2.8km、山香病院まで2.1km",
      hazard="土砂災害警戒区域（掲載による）", land_note="上下水道は同じ敷地の家主宅と共同で、料金は定額。リフォームは家主に相談のうえ可。契約は不動産会社を通す予定（掲載による）",
      setting="village", snote="杵築市山香町。駅にも病院にも近い県道沿い", feats=["築100年の古民家", "広い日本庭園", "カフェや民宿にも"],
      eye="築100年の古民家に、手入れの行き届いた日本庭園がついている。月2万9千円。駅まで2.8kmと出やすく、古民家カフェや民宿を始めたい人にも向く。裏山ではタケノコと栗が採れる。",
      must=["449", "29000円", "97.52", "300平方メートル", "約100年"]),
 dict(KIT, id="oita-kitsuki-424", key="293", place="大字向野", no="424", deal="売買", price=800, price_text="800万円（応相談）",
      built="築約100年（掲載による）", year=1926, fa=248.34, la=1000.9, rooms="5K以上", util="井戸、浄化槽・水洗トイレ、ガス給湯、灯油ボイラーの風呂",
      cond=2, cnote="多少の改修が要る（掲載による）", annex="駐車5台、倉庫", access="西屋敷駅まで1.0km、国道10号沿い",
      hazard="資料に記載なし。地図で確認", land_note="田878㎡・畑46㎡・山林3,572㎡つき。農地の取得は農業委員会への申請が要る。家財は要らない物を買主負担で撤去（掲載による）",
      setting="village", snote="杵築市山香町向野。国道10号沿い", feats=["築約100年の元店舗つき住宅", "駅まで1km", "田畑と山林つき"],
      eye="国道10号沿いに建つ築約100年の店舗つき住宅。1階の店の部分をそのまま生かせば、商いと暮らしを一軒で回せる。駅まで1km、田畑と山林もついてくる。",
      must=["424", "800万円", "248.34", "1000.9", "築約100年"]),
 dict(pref="大分県", muni="国東市", gun="", src="oi_kunisaki", id="oita-kunisaki-414", key="414", place="国東町小原", no="414", deal="売買", price=50, price_text="50万円",
      built="不詳（100年くらいと掲載）", year=None, fa=117.35, la=478.09, rooms="5部屋以上", structure="木造セメント瓦葺2階建て",
      util="地域の共同水道、汲み取り、プロパンガス（ガス給湯器と灯油ボイラーは使えるか未確認）", cond=3,
      cnote="壁・床板・柱に補修が要る。家財は処分済み（掲載による）", annex="物置（平屋）、畑207㎡、軽トラ1台分の駐車", access="七巻神社バス停まで100m、大分空港まで11.8km",
      hazard="ハザードマップの区域外（掲載による）", land_note="前の道から家までは軽トラほどの幅の坂道。畑にある墓は売買が決まったあと所有者が撤去する（掲載による）",
      setting="village", snote="国東市国東町小原。高台の見晴らしのよい場所", feats=["築100年ほどの2階建て", "50万円", "家財は片付け済み"],
      eye="築100年ほどの2階建てが50万円。高台にあって見晴らしがいい。家財は片付いていて、すぐに直しにかかれる。家までの道は軽トラがやっと通る坂。",
      must=["414", "500000円", "117.35", "478.09", "100年くらい"], office="国東市まちづくり推進課（空き家バンク）", tel="0978-72-5186"),
 dict(pref="宮崎県", muni="国富町", gun="東諸県郡", src="mz_kunitomi", id="miyazaki-kunitomi-017", key="house_001724.html", place="八代北俣", no="017", deal="売買", price=300, price_text="300万円",
      built="1909年（明治42年）頃", year=1909, fa=110.74, la=None, rooms="", structure="木造平屋建て",
      util="上水道", cond=2, cnote="補修が要る（掲載による）", annex="駐車3台以上", access="八代小学校区",
      hazard="資料に記載なし。地図で確認", land_note="都市計画区域外（掲載による）",
      setting="village", snote="国富町八代北俣字若宮", feats=["明治42年ごろの平屋", "土間と続き間の6部屋", "300万円"],
      eye="明治42年ごろの平屋で、土間を中心に和室が田の字に並ぶ。縁側をぐるりと回したガラス戸が残っている。300万円。",
      must=["017", "3000000円", "110.74", "明治42年"], office="国富町企画政策課（空き家バンク）", tel="0985-75-3126"),
 dict(pref="宮崎県", muni="川南町", gun="児湯郡", src="mz_kawaminami", id="miyazaki-kawaminami-040", key="%e3%80%80040%e3%80%91/", place="平田", no="040", deal="売買", price=320, price_text="320万円（山林を含む、要相談）",
      built="1946年（昭和21年）", year=1946, fa=117.45, la=510.0, rooms="", structure="木造（瓦・亜鉛メッキ鋼板葺）",
      util="上水道、水洗（洋式）、ガスの風呂", cond=2, cnote="掲載に補修の記載なし。内覧で確かめること", annex="駐車2台以上、山林1,963㎡", access="通山小学校まで1.1km、国光原中学校まで2.9km",
      hazard="資料に記載なし。地図で確認", land_note="山林1,963㎡を含む価格（要相談）。取扱はタチカワハウジングセンター（掲載による）",
      setting="village", snote="川南町平田。台地の上の農村", feats=["昭和21年の平屋", "山林1,963㎡つき", "水洗トイレ"],
      eye="昭和21年の平屋で、和室4つが田の字に並び、居間と洋室がつく。トイレは水洗。山林1,963㎡も一緒に320万円。",
      must=["040", "320万円", "117.45", "510.00", "昭和21年"], office="タチカワハウジングセンター（川南町空き家バンクの取扱事業者）", tel="0983-27-4551",
      imgs=[("https://life-kawaminami.jp/wp-content/uploads/2026/08/31e010ea77d697ed6c0c3a9fb6841664.jpg", False), ("https://life-kawaminami.jp/wp-content/uploads/2026/04/31e010ea77d697ed6c0c3a9fb6841664.png", False), ("https://life-kawaminami.jp/wp-content/uploads/2026/04/09bbc67ecb3712daf0966a96c43dfd95.png", True)]),
]

CREDIT = {"oi_kitsuki": "杵築市空き家バンク", "oi_kunisaki": "国東市空き家バンク", "mz_kunitomi": "国富町空き家バンク（えがおくにとみ）", "mz_kawaminami": "川南町空き家バンク（川南合衆国）"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, q):
    k = q["key"]
    for r in dets:
        u = r["url"].split("?")[0].rstrip("/")
        if u.endswith("/" + k) or u.endswith("/" + k + ".html") or u.endswith(k.rstrip("/")):
            return r
    raise KeyError(k)


def pre(bank, pkey):
    out = []
    for ln in (PRE / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey and len(a) >= 5:
            out.append((int(a[1]), a[-1]))
    seen, res = set(), []
    for i, u in out:  # 同じ物件を2回描いたときの重複を外す
        if (i, u) not in seen:
            seen.add((i, u)); res.append((i, u))
    return res


def check(q, r):
    bz = Z(re.sub(r"\s+", "", r["body"])).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    assert not re.search("交渉中|商談中|成約済|契約中", bz[:600]), q["id"]
    if q["src"] == "oi_kitsuki":
        assert not any("estate_status" in u for u in r["imgs"]), (q["id"], "状態の札あり")


def images(q):
    cap = lambda u, pl: {"url": u, "caption": "間取り図（元の掲載）", "plan": True} if pl else {"url": u, "caption": ""}
    s = q["src"]
    if s == "oi_kitsuki":
        rows = [(i, u) for i, u in pre(s, q["key"]) if "/material/recruit/" in u]
        return [cap(u, False) for i, u in rows if i != 1][:14] + [cap(u, True) for i, u in rows if i == 1]
    if s == "oi_kunisaki":
        rows = [(i, u) for i, u in pre(s, "414_html") if "/uploaded/life/" in u and u.endswith("_img.jpg")]
        return [cap(u, False) for i, u in rows if i <= 15][:14] + [cap(u, True) for i, u in rows if i == 16]
    if s == "mz_kunitomi":
        rows = [u for i, u in pre(s, "house_001724_html") if "560xauto" in u]
        return [cap(u, False) for u in rows if "IMG_" in u] + [cap(u, True) for u in rows if "IMG_" not in u]
    if s == "mz_kawaminami":
        return [cap(u, pl) for u, pl in q["imgs"]]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q["src"]), q)
        check(q, r)
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        imgs = images(q)
        assert sum(1 for i in imgs if i.get("plan")) == 1 and len(imgs) >= 2, (q["id"], imgs)
        phs["props"][p["id"]] = {"images": imgs, "credit": "写真：" + CREDIT[q["src"]] + "の掲載", "credit_url": r["url"], "geo_q": geo}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("oita/miyazaki", len(P))


if __name__ == "__main__":
    main()
