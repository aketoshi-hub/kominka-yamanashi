"""岐阜県の第2弾：八百津町（ほぼ山不動産＝町の空き家バンク）と中津川市（中津川に住もう！の空き家バンク）。
表の値は data/raw/banks/gf_yaotsu.json / gf_nakatsugawa.json の文字から写し、check() で元の文字に入っているかを確かめる。見立ては手で書いた。
add_gifu.py（飛騨市）のあとに走らせる。
  python3 scripts/add_gifu2.py
"""
import json
import re
import unicodedata
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "岐阜県"
C = "2026-12-11"
Z = lambda s: unicodedata.normalize("NFKC", s)

# 八百津町：物件No、場所、見立て
YAOTSU = [
 ("283", "久田見", "village", "八百津の北の高原、久田見の集落", 3, "天井に穴、畳が落ちた部屋あり", "明治35年", 1902,
  ["明治35年の家", "敷地2,111㎡（田畑・山林あり）", "50万円"],
  "書類上は明治35年。土間が玄関から奥の台所まで抜ける造りが残る。台所の天井が崩れて大きな穴が開き、北の和室は畳が落ちていると、町の担当者がそのまま書いている。下水にはつながっている。相続登記がまだ終わっていないので、引き渡しまで時間がかかることがある。直す腕がある人にとっては、50万円で敷地2千㎡を手に入れる話になる。"),
 ("274", "八百津", "town", "八百津の町なか。小学校と役場まで歩いて10分", 2, "掲載に大きな傷みの記載なし。見学で確認", "大正3年", 1914,
  ["大正3年の古民家", "土間・梁・土壁が見える", "縁側と庭、家の前に駐車"],
  "大正3年の家で、玄関は土間、天井の梁と土壁がそのまま見える。風呂は別棟で、縁側から廊下を渡って行ける。庭の椿と木蓮を縁側から眺める家。小学校と役場まで歩いて10分、下水道の受益者負担金は納付済み。古民家の手触りを残したまま、町の便利さも取れる一軒。"),
 ("265", "八百津", "town", "八百津の町、坂の途中。2階からちらっと木曽川", 2, "駐車場なし、トイレは汲み取り", "昭和6年", 1931,
  ["昭和6年、7DKの広い家", "敷地538㎡、小屋つき", "200万円"],
  "昭和6年の7DK。坂の途中に建つので前が開け、2階の部屋は全部南向きで木曽川が少し見える。駐車場がなく、トイレは汲み取りで下水道への接続工事が要ると町が書いている。敷地は538㎡あるので、駐車場を造成して水回りを直す、この2つを最初の工事に組むこと。"),
 ("266", "八百津", "town", "八百津の町、小さな坂の上", 2, "トイレは2か所とも汲み取り", "昭和3年", 1928,
  ["昭和3年、延床221㎡", "玄関が2つ、倉庫・小屋・山林つき", "200万円"],
  "昭和3年の家で、玄関が2つある。延床221㎡、敷地790㎡に倉庫と小屋、山林がつき、車1台のガレージもある。トイレは2か所とも汲み取り。玄関が分かれているので、二世帯や、住まいと仕事場を分ける使い方がしやすい。"),
 ("243", "八百津", "town", "八百津の町なか、道路に面した元洋品店", 2, "掲載に大きな傷みの記載なし。見学で確認", "昭和4年", 1929,
  ["昭和4年の元呉服屋（洋品店）", "延床304㎡、蔵つき", "599万円（699万円から値下げ）"],
  "昭和4年の元洋品店。店の小上がりから住まいに上がると8帖の続き間があり、グレーの土壁、欄間、天井の造りがいい。北の縁側の先に小さな庭と蔵。道路の向かいに車を何台も置ける土地がある。令和8年9月に699万円から599万円に下がった。店として使える間取りがそのまま残っているので、カフェや宿を始める人が見るべき家。"),
 ("55", "八百津", "town", "八百津の旧商店街", 2, "裏のはなれは状態がよくないと掲載", "大正2年", 1913,
  ["大正2年の店舗兼住居", "店舗と事務室で入口が別", "敷地941㎡、倉庫・はなれつき"],
  "大正2年の店舗兼住居で、1階に広い店と事務室、住まい、2階に3部屋。店と事務室は入口が別なので、2つの商いを並べられる。店の横に倉庫があり、裏手のはなれは状態がよくないと書かれている。敷地は941㎡と広い。"),
 ("272", "久田見", "village", "久田見の山あい、南へゆるく下る敷地", 3, "屋根の全面葺き替え・浄化槽が必須、再建築不可", "昭和20年", 1945,
  ["昭和20年の家", "南へ開けたのどかな眺め", "40万円（再建築不可）"],
  "昭和20年の家が40万円。安い理由は町がはっきり書いている。棟の瓦がずれていて屋根の全面葺き替えが必須、排水がつながっていないので浄化槽が必須、接道がないので建て替えはできない。通行は隣の土地の所有者から許可をもらっている。それでも南へ開けた眺めは金で買えない、という家。"),
 ("62", "久田見", "village", "久田見の奥、人通りの少ない静かな場所", 3, "北の和室の床が抜け、雨漏りの跡、汲み取り", "不明（古民家として掲載）", None,
  ["かまどが残る古民家", "広い土間、9DK", "150万円（宅地379㎡＋畑776㎡）"],
  "台所にかまど、広い土間が残る古民家。北の和室の床が腐って抜け、雨漏りの跡が数か所、トイレは汲み取りで、町も大規模な改修が要ると書いている。延床は調査中。令和8年7月に150万円まで下がった。目の前に太陽光パネルが並ぶので、眺めは見学で確かめること。"),
]

# 中津川市：ページ番号、場所、見立て
NAKATSU = [
 ("25980", "蛭川", "village", "蛭川の集落。総合事務所まで約0.4km", 2, "風呂・トイレ・キッチンに修繕が必要", 1926,
  ["大正15年の高床式平屋", "畑・田（計1,406㎡）も込み", "70万円"],
  "大正15年の木造瓦葺の高床式平屋、4DK。風呂、トイレ、キッチンに修繕が要り、トイレは汲み取り、排水は自然排水。下水道につなげられる地域なので、水回りを直すときに一緒に接続できる。畑284㎡と田1,122㎡が価格に入っている。農地を取るには農地法3条の許可が要る。"),
 ("25931", "加子母", "woods", "加子母の山あい。中津川駅から車で約50分", 2, "給湯設備の設置が必要", 1920,
  ["大正9年、10LDKの2階建て", "山林2万8千㎡を含む約3万3千㎡", "395万円"],
  "大正9年の木造瓦葺2階建て、10LDK。上水道と下水道、水洗トイレはあり、給湯設備だけ付け直しが要る。土地は宅地826㎡に畑、田、山林28,890㎡を合わせて約3万3千㎡。加子母は檜の産地で、山を持って暮らす覚悟がある人向け。敷地の一部が土砂災害のイエローゾーンにかかる。"),
 ("12985", "駒場", "town", "中津川の市街地。中津川駅から車で約6分", 2, "床などに修繕が必要。直ちに入居可", 1949,
  ["昭和24年の平屋（昭和49年増築）", "中津川駅から車で6分", "350万円"],
  "昭和24年の平屋に昭和49年の増築。水洗の洋式トイレがあり、床などの修繕は要るが直ちに入居できると書かれている。耐震補強はしていない。駐車場がなく、近くの貸駐車場を借りることになる。市街地で小さく暮らすための家。"),
]


# 八百津町の掲載は設備の欄がないので、本文に書かれた分だけ
YUTIL = {"283": "下水道に接続済み（掲載）", "274": "下水道の受益者負担金は納付済み、風呂は別棟", "265": "トイレ 汲み取り（下水道への接続工事が必要、受益者負担金は納付済み）",
         "266": "トイレ 2か所とも汲み取り", "272": "上水道あり、排水はつながっておらず浄化槽の設置が必要", "62": "トイレ 汲み取り、台所にかまど"}


def rec_of(name, key):
    d = json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))
    return [x for x in d["details"] if key(x)]


def check(p, body):
    bz = Z(body).replace(" ", "").replace(",", "")
    for k in ("floor_area", "land_area"):
        if p.get(k):
            assert f'{p[k]:.2f}'.rstrip("0").rstrip(".") in bz, (p["id"], k)
    if p.get("price"):
        assert f"{p['price']:g}万円" in bz or str(int(p["price"] * 10000)) in bz, (p["id"], "price")
    assert p["src_no"].replace("No.", "").replace("NO.", "") in Z(body), (p["id"], "no")


def base(pid, muni, place, geo, src, no, url, office, tel, setting, snote, cond, cnote, built, year, feats, eye, price, fa, la, rooms, util, access, hazard, annex="", law="", land_note="", structure="木造"):
    return {"id": pid, "pref": PREF, "muni": muni, "place": place, "geo_q": geo, "src": src, "src_no": no, "url": url, "office": office, "tel": tel,
            "deal": "売買", "price": price, "price_text": f"{price:g}万円", "built": built, "year": year, "structure": structure, "roof": "", "floors": "",
            "floor_area": fa, "land_area": la, "rooms": rooms, "annex": annex, "cond": cond, "cond_note": cnote, "utilities": util, "setting": setting,
            "setting_note": snote, "features": feats, "eye": eye, "ease": {3: 1, 2: 2, 1: 3}[cond], "ease_note": cnote, "access": access, "hazard": hazard,
            "beams": "", "land_note": land_note, "law": law, "checked": C}


def yaotsu():
    out = []
    for no, place, setting, snote, cond, cnote, built, year, feats, eye in YAOTSU:
        r = rec_of("gf_yaotsu", lambda x: re.match(rf"\s*{no}[．.\s　]", Z(x["title"])))[0]
        b = Z(re.sub(r"\s+", " ", r["body"]))
        t = b[b.find("物件No"):b.find("物件写真")]
        g = lambda lab, nxt: re.search(rf"{lab} (.*?) {nxt}", t).group(1).strip()
        price = int(re.search(r"(\d+)万円", g("価格", "土地面積")).group(1))
        land_s, fl_s = g("土地面積", "建物"), g(r"建物\(専有\)面積", "その他")
        la = float(re.search(r"([\d.]+)", land_s.replace(",", "")).group(1))
        fa = float(re.search(r"([\d.]+)", fl_s).group(1)) if re.search(r"\d", fl_s) else None
        other = re.search(r"その他 (.*?) 間取り", t)
        other = other.group(1).strip() if other else ""
        other = "" if other.startswith("間取り") else other
        rooms = re.search(r"間取り (.*?) 間取り", t).group(1).strip()
        assert built.split("（")[0] in b or year is None, no
        p = base(f"gifu-yaotsu-{no}", "八百津町", place, f"岐阜県加茂郡八百津町{place}", "gf_yaotsu", f"No.{no}", r["url"], "八百津町役場 地域振興課", "0574-43-2111",
                 setting, snote, cond, cnote, built, year, feats, eye, price, fa, la, rooms, "", "", "資料に記載なし。地図で確認",
                 annex=other if other and other not in ("-",) else "", land_note=("地目：" + g("地目", "価格")) if "田" in g("地目", "価格") or "山林" in g("地目", "価格") else "",
                 law="接道がなく再建築不可（掲載）" if "再建築ができません" in b else "")
        p["utilities"] = YUTIL.get(no, "")
        if no == "62":
            p["land_note"] = "宅地379.1㎡のほか畑776㎡"
        check(p, r["body"])
        ims = [u for u in dict.fromkeys(r["imgs"]) if "/wp-content/uploads/" in u]
        # 2枚目が間取り図（ページの「間取り」欄）。写真を先に、間取りを最後に
        plan = ims[1] if len(ims) > 1 and not re.search(r"/(DSC|CIMG)", ims[1]) else None
        photos = [u for u in ims if u != plan][:11]
        imgs = [{"url": u, "caption": ""} for u in photos] + ([{"url": plan, "caption": "間取り図（元の掲載）", "plan": True}] if plan else [])
        out.append((p, {"images": imgs, "credit": "写真：八百津町空き家バンク（ほぼ山不動産）の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}))
    return out


def nakatsu():
    out = []
    for page, place, setting, snote, cond, cnote, year, feats, eye in NAKATSU:
        r = rec_of("gf_nakatsugawa", lambda x: x["url"].endswith(f"/{page}.html"))[0]
        b = Z(re.sub(r"\s+", " ", r["body"]))
        t = b[b.find("物件番号"):b.find("< 前の物件")]
        no = re.search(r"物件番号 (売\S+?)(?:【|\s)", t).group(1)
        price = int(re.search(r"価 格 ([\d,]+)円", t).group(1).replace(",", "")) // 10000
        fa = float(re.search(r"建物面積 ([\d.,]+)", t).group(1).replace(",", ""))
        la = float(re.search(r"(?:土地面積|敷地) ([\d.,]+)", t).group(1).replace(",", ""))
        rooms = re.search(r"間取り (\S+)", t).group(1)
        built = re.search(r"建築年 (.+?) その他", t).group(1).replace(" (", "（").replace(")", "）").replace(" 増築 ", "、増築 ")
        acc = re.search(r"最寄駅 (.+?) 間取り", t).group(1)
        m = re.match(r"(.+?駅)\s*\(?車で(約\d+分)\)?\s*(?:([\d.]+)\s*\(km\)|\(([\d.]+)km\))?", acc)
        if m:
            acc = f"{m.group(1)}から車で{m.group(2)}" + (f"（{m.group(3) or m.group(4)}km）" if (m.group(3) or m.group(4)) else "")
        util = "、".join(f"{k} {v}" for k, v in re.findall(r"■ ?(水道|排水|ガス|風呂|トイレ)[:：] ?(\S+)", t))
        if not util and "水洗" in t:
            util = "トイレ 洋式・水洗"
        st = re.search(r"構造[:：] ?(\S+)|■ ?(木造\S+)", t)
        p = base(f"gifu-nakatsugawa-{no.replace('売', '').lower()}", "中津川市", place, f"岐阜県中津川市{place}", "gf_nakatsugawa", no, r["url"],
                 "中津川市 地域づくり協働課（担当の協力事業者を案内）", "0573-66-1111", setting, snote, cond, cnote, built, year, feats, eye, price, fa, la, rooms,
                 util, acc, "敷地の一部が土砂災害警戒区域（イエローゾーン）と掲載" if "イエローゾーン" in t else "土砂災害警戒区域と掲載" if "土砂災害警戒区域" in t else "資料に記載なし。地図で確認",
                 land_note=re.search(r"土地面積 [\d.,]+(?:㎡|m2)\((.+?)\)", t).group(1) if re.search(r"土地面積 [\d.,]+(?:㎡|m2)\(", t) else "",
                 structure=(st.group(1) or st.group(2)) if st else "木造")
        p["land_note"] = p["land_note"].replace("m2", "㎡").replace(":", " ").replace("/", "、").replace("田 2529、", "田 2,529㎡、")
        if page == "25980":
            p["land_note"] += "。別に畑284㎡と田1,122㎡を同時売却（価格に含む）"
        check(p, r["body"])
        ims = [re.sub(r"-\d+x\d+(\.\w+)$", r"\1", u) for u in dict.fromkeys(r["imgs"]) if re.search(r"/uploads/[0-9a-f]{32}-\d+(-\d+)?-(298x\d+|\d+x298)\.|/uploads/[0-9a-f]{32}-(298x\d+|\d+x298)\.|/uploads/LDK", u)]
        # サイズの付かない大きな画像が1枚ある（物件の図面）。間取りとして最後に置く
        big = [u for u in r["imgs"] if re.search(r"/uploads/[0-9a-f]{32}(-\d+)?\.jpg$", u)]
        out.append((p, {"images": [{"url": u, "caption": ""} for u in ims[:14]] + [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in big[:1]], "credit": "写真：中津川市空き家バンク（中津川に住もう！）の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}))
    return out


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    new = yaotsu() + nakatsu()
    ids = {p["id"] for p, _ in new}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for p, ph in new:
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("gifu2", len(new))


if __name__ == "__main__":
    main()
