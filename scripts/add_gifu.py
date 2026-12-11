"""岐阜県の古民家を properties.json と photo_sources.json に足す。
出典は県住宅課の「空家等対策」ページ（https://www.pref.gifu.lg.jp/page/3584.html）から辿った市町村の空き家バンクだけ。
飛騨市は市の「飛騨市住むとこネット」の物件ページ。表の値は data/raw/banks/gf_hida.json の文字から機械で写し、見立ては手で書いた。
  python3 scripts/add_gifu.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "岐阜県"
C = "2026-12-11"
HB = "https://www.city.hida.gifu.jp/site/sumutokonet/"
FIELDS = ["登録日", "住所地", "価格", "構造", "建築年", "建物面積（平方メートル）", "敷地面積（平方メートル）", "田畑（平方メートル）", "その他（平方メートル）",
          "建ぺい率", "容積率", "補修要否", "補修費用", "設備状況等", "電気", "ガス", "風呂", "水道", "下水道", "トイレ", "テレビ受信", "駐車場", "車庫", "庭",
          "菜園", "物置き", "町内会", "ペット連れ", "主要施設等への距離", "駅", "バス停", "市役所", "病院", "消防署", "特記事項", "物件PR等", "地図の読み込み"]
# 山林などの付き方は物件PRの文から手で（PRの全文は長すぎるので）
LAND_NOTE = {"413": "山林8筆（約28,500坪）つき", "414": "山林8筆・原野1筆つき", "394": "山林・原野・農地あり（詳細は問い合わせ）"}


# 間取り図の画像（目で確かめた番号。81362 の 41616・41621 は取り込めず、81362 と 87835 は元に間取りなし）。小さい画像は間取りとして印を付けないと取り込みで落ちる
PLAN = {"81288": ("48203",), "81279": ("48401",)}
# 本文のリンクにだけある画像
EXTRA = {"87835": ["https://www.city.hida.gifu.jp/uploaded/image/46756.jpg"]}
# 46756 は見たらトイレの写真だった（間取りではない）


def hida_fields(body):
    """表のラベルを上から順に探す（「下水道 下水道」のように値とラベルが同じ字でも切れないように）。"""
    b = re.sub(r"\s+", " ", body).replace("\u200b", "")
    b = b[b.find("登録日"):]
    b = re.sub(r"(建物面積|敷地面積) ?(?:（平方メートル）)? ", r"\1（平方メートル） ", b)
    hits, pos = [], 0
    for a in FIELDS:
        i = b.find(a + " ", pos)
        if i < 0 or (hits and i - pos > 600):
            continue
        hits.append((a, i))
        pos = i + len(a)
    out = {}
    for n, (a, i) in enumerate(hits):
        j = hits[n + 1][1] if n + 1 < len(hits) else i + 300
        out[a] = b[i + len(a):j].strip()
    out["建築年"] = out.get("建築年", "")
    for k in ("建物面積（平方メートル）", "敷地面積（平方メートル）"):
        m = re.search(r"([\d,]+\.?\d*)", out.get(k, ""))
        if m and not out[k].startswith("宅地のみ"):
            out[k] = m.group(1)
    m = re.search(r"仲介業者 (.+?) (?:電話番号|TEL) ([\d-]+)", b)
    out["業者"], out["業者電話"] = (m.group(1).strip(), m.group(2)) if m else ("", "")
    return out


def built(s):
    """「昭和7年1932年（土蔵 明治20年）」→「昭和7年（1932年）、土蔵は明治20年」"""
    m = re.match(r"(\d{4})年\s*（?((?:明治|大正|昭和)\d+年)）?$", s.strip())
    if m:
        return f"{m.group(2)}（{m.group(1)}年）"
    m = re.match(r"((?:明治|大正|昭和)\d+年)\s*（?(\d{4})年）?\s*(?:（(\S+?)\s*((?:明治|大正|昭和)\d+年)）)?", s)
    if not m:
        return s
    t = f"{m.group(1)}（{m.group(2)}年）"
    return t + (f"、{m.group(3)}は{m.group(4)}" if m.group(3) else "")


def access(f):
    """駅が遠い（5km超）ときはバス停を出す"""
    st, bus = f.get("駅", ""), f.get("バス停", "")
    km = num(re.sub(r"^.*約", "", st)) if "km" in st else None
    if bus and (not st or (km and km > 5)):
        return f"{bus}（バス停）" + (f"、{st}" if st else "")
    return st


def num(s):
    m = re.search(r"[\d,]+\.?\d*", s or "")
    return float(m.group(0).replace(",", "")) if m else None


# 飛騨市：ページ番号、町、場所、見立て（手で書いた部分）
HIDA = [
 ("84037", "河合町", "元田", "woods", "河合町の山あい、元田の集落。バス停まで約100m",
  ["明治18年の古民家", "山林8筆（約2万8千坪）つき", "290万円"], 1, "床・外壁・建具の改修が前提",
  "明治18年に建った古民家に、山林8筆、約2万8千坪がついて290万円。床、外壁、建具サッシは傷みが激しく、改修が要ると業者自身が書いている。水洗トイレと浄化槽はある。家を直しながら、山の手入れまで暮らしに組み込める人向けの物件。"),
 ("84177", "古川町", "畦畑", "woods", "古川の町から車で15分ほどの山あい、畦畑",
  ["大正12年の古民家", "土蔵・板倉・竈・養蚕の跡", "山林8筆と原野つき"], 1, "上水道なし。水の確保から",
  "大正12年の古民家で、土蔵と板倉、外トイレが附属する。台所には竈が残り、2階には養蚕の跡がある。上水道は引き込まれておらず下水もないので、井戸か沢水か、水をどう確保するかを最初に決めること。山林8筆と原野1筆がつく。"),
 ("82858", "河合町", "有家", "village", "河合町の有家。診療所と温泉まで約1.2km",
  ["大正12年、延床376㎡の大きな家", "畑604㎡つき", "150万円"], 2, "多少の補修。広さに見合う維持費を",
  "大正12年の家で、延床は376㎡と大きい。敷地に604㎡の畑があり、薪で沸かす風呂が残る。補修は「多少」と書かれ、水洗トイレと浄化槽もある。この広さを全部暖めるのは無理なので、暮らす部屋を決めて断熱し、残りは作業場や貸し間として割り切ると回る。"),
 ("81757", "宮川町", "杉原", "village", "JR高山線 杉原駅から約400m。温泉「おんり〜湯」まですぐ",
  ["明治28年の家", "杉原駅まで約400m", "水洗トイレ・浄化槽あり"], 2, "多少の補修",
  "明治28年の家が、JR高山線の杉原駅から歩いて5分ほどの場所にある。補修は多少、水洗トイレと浄化槽、上水道も来ている。宮川の奥は雪が深いので、屋根の雪下ろしをどうするかを見学で聞いておきたい。"),
 ("81742", "宮川町", "打保", "village", "JR高山線 打保駅から約200m",
  ["昭和7年の家", "打保駅まで徒歩5分", "近くに畑547㎡、50万円"], 2, "多少の補修。汲み取り",
  "昭和7年の家が50万円。打保駅まで歩いて5分で、近くに547㎡の畑がつく。トイレは汲み取り。宮川の山あいで、冬は雪に閉ざされる日がある土地なので、冬を一度越してみる覚悟で選ぶ家。"),
 ("81362", "神岡町", "船津", "town", "神岡の中心の住宅街。振興事務所まで約700m",
  ["昭和7年の母屋と明治20年の土蔵", "延床277.99㎡、駐車5台分", "190万円"], 1, "大幅な補修。2階に雨漏りの傷み",
  "昭和7年の母屋の中心に、明治20年の土蔵が建つ。和室は広く、業者は民泊にも勧めている。建物の裏側の2階和室に雨漏りの傷みがあるので、屋根を先に直すこと。駐車は向かいと徒歩1分の場所に5台分ある。"),
 ("87835", "神岡町", "船津", "town", "神岡の本町商店街沿い。金融機関やコンビニが近い",
  ["昭和5年の家", "蔵と駐車スペースつき", "250万円"], 2, "一部に要修繕箇所",
  "神岡の本町商店街に面した昭和5年の家で、蔵と駐車スペースがある。補修は多少で、水洗トイレと浄化槽が入っている。商店街沿いなので、1階の通り側を店やギャラリーに開く使い方も考えられる。"),
 ("86910", "神岡町", "船津", "town", "神岡消防署から南へ200mの住宅地",
  ["昭和7年の6DK", "屋根付き駐車2台・中庭", "賃貸 月73,000円"], 3, "補修不要の賃貸",
  "昭和7年の6DKを月73,000円で借りられる。補修は不要とされ、エアコン2台、屋根付きの駐車場2台、中庭がある。大洞水道（山水）も来ている。古い家での暮らしを、買う前に借りて試したい人に向く。"),
 ("79671", "神岡町", "船津", "town", "神岡の市街地、大通りから一本入った静かな場所",
  ["昭和7年の家", "車庫1台分", "180万円"], 1, "大幅な補修",
  "昭和7年の家で、神岡の市街地にありながら大通りに面していないので静か。上下水道と水洗トイレはあるが、補修は「大幅に必要」とされている。延床85㎡と小さく、改修の範囲を絞りやすい。"),
 ("81288", "神岡町", "東町", "town", "神岡の中心。スーパーと病院まで歩いてすぐ",
  ["昭和18年の家", "スーパー・病院まで徒歩すぐ", "50万円、風呂なし"], 1, "大幅な補修。風呂なし",
  "昭和18年の家が50万円。風呂がなく、トイレは汲み取りで、補修は大幅に要る。その代わり神岡の中心で、スーパーも病院も歩いてすぐ。土砂災害のイエローゾーンにかかると書かれているので、地図で範囲を確かめること。"),
 ("81279", "神岡町", "船津", "town", "神岡の中心に近い見晴らしのいい場所",
  ["大正14年の家", "売主から修繕費の補助あり", "5万円（再建築不可）"], 1, "大幅な補修。再建築不可",
  "大正14年の家が5万円。法定道路に接していないので建て替えはできないが、規定の範囲のリフォームはできる。売主から修繕費の補助があると書かれている。一部が土砂災害のイエローゾーン。壊さずに直して使い続けることが前提の家。"),
]


def main():
    raw = {x["url"]: x for x in json.loads((RAW / "gf_hida.json").read_text(encoding="utf-8"))["details"]}
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if not p["id"].startswith("gifu-hida-")]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("gifu-hida-")}
    for page, town, place, setting, snote, feats, ease, enote, eye in HIDA:
        r = raw[HB + page + ".html"]
        f = hida_fields(r["body"])
        no = re.search(r"登録No\.(\d+)", r["title"]).group(1)
        yy = re.search(r"(明治|大正|昭和)(\d+)年", f["建築年"])
        year = {"明治": 1867, "大正": 1911, "昭和": 1925}[yy.group(1)] + int(yy.group(2))
        rent = "賃貸" in r["title"] and "売買" not in r["title"]
        price = None if rent else num(f["価格"].split("賃貸")[0])
        land = f.get("敷地面積（平方メートル）", "")
        bad = f.get("補修要否", "")
        cond = 3 if "大幅" in bad else 2 if "多少" in bad else 1 if "不要" in bad else 0
        util = "、".join(f"{k} {f[k]}" for k in ("電気", "ガス", "風呂", "水道", "下水道", "トイレ") if f.get(k))
        addr = re.sub(r"\s+", "", f["住所地"])
        p = {"id": f"gifu-hida-{no}", "pref": PREF, "muni": "飛騨市", "place": f"{town}{place}", "geo_q": "岐阜県" + re.sub(r"\d.*$", "", addr),
             "src": "gf_hida", "src_no": f"登録No.{no}", "url": HB + page + ".html",
             "office": f'{re.split(r" 飛騨市| 高山市", f["業者"])[0]}（飛騨市空き家バンクの仲介業者）', "tel": f["業者電話"],
             "deal": "賃貸" if rent else "売買", "price": price,
             "price_text": re.sub(r"\s+", "", f["価格"].split("敷金")[0].replace("売買 - 円", "").replace("賃貸 - 円／月", "")).replace("売買", "").replace("賃貸", "賃貸 ") or "資料で確認",
             "built": built(f["建築年"]), "year": year, "structure": f["構造"].split(" ")[0], "roof": "", "floors": "",
             "floor_area": num(f.get("建物面積（平方メートル）")), "land_area": num(land.replace("宅地のみ", "")) if land else None,
             "rooms": "", "annex": "", "cond": cond, "cond_note": f"掲載の補修要否は「{bad}」" if bad else "資料で確認",
             "utilities": util, "setting": setting, "setting_note": snote, "features": feats, "eye": eye, "ease": ease, "ease_note": enote,
             "access": access(f), "hazard": "イエローゾーン（土砂災害警戒区域）と掲載" if "イエローゾーン" in r["body"] else "資料に記載なし。地図で確認",
             "beams": "", "land_note": LAND_NOTE.get(no, ""), "law": "", "checked": C}
        if re.fullmatch(r"[\d,]+万", p["price_text"]):
            p["price_text"] += "円"
        if p["price_text"].startswith("賃貸"):
            p["price_text"] = "賃貸 " + re.search(r"[\d,]+円／月", f["価格"]).group(0).replace("／", "/")
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        assert p["floor_area"] and str(p["floor_area"]).rstrip("0").rstrip(".") in r["body"], p["id"]
        props.append(p)
        ims = list(dict.fromkeys(u for u in r.get("imgs", []) if "/uploaded/image/" in u))[:12]
        ims += [u for u in EXTRA.get(page, []) if u not in ims]
        phs["props"][p["id"]] = {"images": [dict({"url": u, "caption": ""}, **({"plan": True} if u.rsplit("/", 1)[1].split(".")[0] in PLAN.get(page, ()) else {})) for u in ims], "credit": "写真：飛騨市住むとこネット（飛騨市空き家バンク）の物件ページ",
                                 "credit_url": p["url"], "geo_q": p["geo_q"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("gifu", len(HIDA))


if __name__ == "__main__":
    main()
