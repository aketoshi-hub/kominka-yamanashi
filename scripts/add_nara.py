"""奈良県の古民家（宇陀市・下市町・天川村・山添村・五條市・大和郡山市の空き家バンク）を properties.json と photo_sources.json に足す。
data/raw/banks/*.json（collect_banks.py）の物件ページから数字を写し、見立ては手で書いた。交渉状況が「受付中」のものだけ。
問い合わせは各バンクの窓口を務める NPO 空き家コンシェルジュ（物件ページの記載どおり）。
  python3 scripts/add_nara.py
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vendor_bank as vb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
PREF = "奈良県"
C = "2026-12-10"
NPO = ("空き家コンシェルジュ 桜井本部（{b}の窓口）", "0744-45-5210")
BANK = {"uda": ("宇陀市", "宇陀市空き家情報バンク"), "shimoichi": ("下市町", "下市町空き家バンク"), "tenkawa": ("天川村", "天川村空き家バンク"),
        "yamazoe": ("山添村", "山添村空き家バンク"), "gojo": ("五條市", "五條市空き家情報バンク"), "yamatokoriyama": ("大和郡山市", "大和郡山市空き家バンク")}
H = {
 ("uda", "https://udacity-akiyabank.com/bank/88/"): ("village", "宇陀市室生上笠間、室生の山あい", 2, "補修が必要。給湯器などは動作確認が要る（登録の記載）", 3, "離れと蔵つき",
   ["昭和23年の2階建て", "離れ（4部屋）・蔵・倉庫・車庫", "畑つき、300万円"],
   "昭和23年の母屋に、4部屋ある離れと蔵、倉庫、車庫まで並ぶ。風呂は薪と灯油の併用。畑と一緒に売りたいと書かれている。室生寺に近い山あいで、離れを人に貸す部屋や工房にすれば、母屋とは別の使い道が生まれる。"),
 ("uda", "https://udacity-akiyabank.com/bank/ud%e2%97%8b%e2%97%8b/"): ("village", "宇陀市菟田野入谷、山に囲まれた静かな集落", 3, "井戸ポンプと給湯器の交換、雨漏りの修繕が必要（登録の記載）", 2, "雨漏りと水まわりから",
   ["建築時期は不明、古民家として掲載", "8DKの2階建て、倉庫つき", "畑・田・山林つき、250万円"],
   "空き家になって約20年の2階建て。水は井戸で、ポンプと給湯器は交換が要り、雨漏りもある。建築時期は不明だが、古民家として掲載されている。畑と田、山林もつく。まず屋根を直して家を守り、そこから順に手を入れていく家。"),
 ("uda", "https://udacity-akiyabank.com/bank/ud50/"): ("village", "宇陀市室生、室生口大野駅から車で12分", 2, "補修が必要。五右衛門風呂、台所の給湯器は交換が要る（登録の記載）", 2, "車は家の前に停められない",
   ["古民家の平屋、五右衛門風呂が残る", "延床92㎡", "50万円"],
   "五右衛門風呂が残る古民家の平屋が50万円。建築時期は分かっていない。進入路に他人の土地を含むので、家の前に車は停められない。風呂を今の形にするならガスの配管から。荷物の処分も買う側になる。"),
 ("shimoichi", "https://shimoichi-akiyabank.com/bank/si60/"): ("town", "下市町下市、学校まで歩いて3分の町なか", 3, "雨漏りあり、設備の動作は未確認（登録の記載）", 2, "車が入れない",
   ["古民家の2階建て", "学校（下市あきつ学園）まで240m", "80万円"],
   "下市の町なかにある古民家の2階建てで、学校まで歩いて3分。80万円。雨漏りがあり、車は家まで入れない。吉野の入口の古い町で、小さな店と住まいを兼ねる使い方が合いそうだ。"),
 ("shimoichi", "https://shimoichi-akiyabank.com/bank/si72/"): ("field", "下市町栃原、柿畑に囲まれた高台", 3, "大幅な改修が必要、風呂は使えない。水は沢水（登録の記載）", 1, "大幅な改修",
   ["柿畑に囲まれた古民家", "賃貸 月3万円（2年の定期借家）", "柿畑を借りる相談もできる"],
   "柿畑に囲まれ、眺めのいい古民家を月3万円で借りられる。ただ大幅な改修が要り、風呂は使えず、水は沢水。NPOが借り上げて貸す2年の定期借家なので、手を入れる範囲は契約の前に詰めておくこと。道が狭く、普通車は通りにくい。"),
 ("shimoichi", "https://shimoichi-akiyabank.com/bank/si57/"): ("town", "下市町善城、路地裏の長屋", 2, "補修が必要、設備の動作は未確認（登録の記載）", 3, "賃料が安い",
   ["昭和20年の長屋の一軒、5DK", "賃貸 月1万5千円", "持ち主と直接契約"],
   "昭和20年に建った長屋の一軒を、月1万5千円で借りられる。5DKの2階建て。設備は動くか確かめていないと書かれている。持ち主と直接の契約になる。古い長屋で暮らしを試してみるには、これ以上ない値段だ。"),
 ("tenkawa", "https://tenkawa-akiyabank.com/bank/t35/"): ("woods", "天川村広瀬、大峰の山奥", 1, "リフォーム済み（掲載の説明）", 4, "手が入っている",
   ["リフォームされた山奥の古民家", "5LDK、離れに風呂とトイレ", "400万円"],
   "大峰の山奥、天川村にあるリフォーム済みの古民家。建築時期は不明。風呂とトイレは離れにある。スーパーまで車で1時間近くかかる山の中だが、洞川温泉や天河神社のある村で、山の暮らしに入っていく拠点になる。"),
 ("yamazoe", "https://yamazoe-akiyabank.com/bank/ya59/"): ("village", "山添村菅生、名阪国道の山添ICから車で5分", 3, "大幅な補修が必要（入居者負担、登録の記載）", 2, "大幅な補修",
   ["山郷の古民家、6DK", "離れに浴室とトイレ", "300万円"],
   "茶畑の多い山添村の古民家。建築時期は不明。大幅な補修が要り、費用は住む側の負担。名阪国道のICから5分なので、大阪や名古屋への行き来はしやすい。車は軽自動車がすすめられている。"),
 ("gojo", "https://gojocity-akiyabank.com/bank/gj51/"): ("village", "五條市釜窪町、五條ICから車で2分", 3, "一部崩れた所あり、上水道の引き込みと水まわりの改修が必要（登録の記載）", 1, "水道の引き込みから",
   ["古民家、敷地1,218㎡", "駐車10台", "600万円"],
   "1,200㎡を超える敷地に建つ古民家。建築時期は不明で、一部が崩れ、水道も風呂もない。直すというより蘇らせる仕事になる。それでも五條ICから2分、市役所まで3分という場所で、この広さの土地は使い道が多い。"),
 ("yamatokoriyama", "https://yamatokoriyama-akiyabank.com/bank/yk21/"): ("town", "大和郡山市長安寺町、近鉄平端駅から歩いて4分", 2, "補修が必要（登録の記載）", 3, "駅と学校が近い",
   ["駅から徒歩4分の古民家", "離れに浴室とトイレ", "畑331㎡も相談可、200万円"],
   "近鉄平端駅から歩いて4分、小学校まで260mの古民家が200万円。建築時期は不明。浴室とトイレは離れにある。道が狭く軽自動車がすすめられている。奈良や大阪へ通いながら古い家に住みたい人に、場所の良さが光る。"),
}


def g(pat, s):
    m = re.search(pat, s)
    return m.group(1).strip() if m else ""


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("nara-")}
    raw = {k: vb.load(k) for k in BANK}
    n = 0
    for (key, url), (st, stn, cond, condn, ease, easen, feats, eye) in H.items():
        city, bank = BANK[key]
        rec = raw[key][url]
        f = vb.parse(rec["body"])
        b = re.sub(r"\s+", " ", rec["body"])
        if f["_status"] != "受付中":
            print("skip", url, f["_status"]); continue
        no = g(r"登録番号\s*([A-Z]{1,3}\d+)", b)
        addr = g(r"(?:物件の所在地|所在地)\s*(\S+)", b).replace("吉野郡", "")
        yt = f.get("建築時期", "")
        y = vb.year_of(yt)
        built = yt if y else "不明（古民家として掲載）"
        sale = g(r"(?:売買|売却)\s*([\d,.]+)万円", b)
        rent = g(r"賃貸\s*([\d,.]+)万円", b)
        pt = ([f"{float(sale.replace(',', '')):,.0f}万円"] if sale else []) + ([f"賃貸 月{float(rent) * 10000:,.0f}円"] if rent else [])
        eq = g(r"(電気.+?)\s*(?:駐車場|付帯物件)", b[max(b.find("修繕の負担"), b.find("修 繕の負担")):]).replace("設備状況 ", "")
        struct = f.get("構造") or f.get("建物構造") or ""
        pid = f"nara-{key}-{no.lower()}"
        office = NPO[0].format(b=bank)
        p = {"id": pid, "pref": PREF, "muni": city, "place": addr.replace(city, "", 1) or city, "geo_q": f"奈良県{addr if addr.startswith(city) else city + addr}",
             "src": "nara_" + key, "src_no": f"登録番号{no}", "url": url, "office": office, "tel": NPO[1],
             "deal": "・".join(x for x, v in (("売買", sale), ("賃貸", rent)) if v), "price": float(sale.replace(",", "")) if sale else None,
             "price_text": "／".join(pt) or "価格は窓口に確認", "built": built, "year": y, "structure": struct, "roof": "",
             "floors": "2階建て" if "2階" in (struct + f.get("間取り", "")) else "", "floor_area": vb.sqm(f.get("延べ床面積") or f.get("延床面積")),
             "land_area": vb.sqm(f.get("敷地面積")), "rooms": f.get("間取り", "")[:80],
             "annex": " ".join(x for x in (f.get("付帯物件", ""), f.get("空き地等", "")) if x)[:80],
             "cond": cond, "cond_note": condn, "features": feats, "setting": st, "setting_note": stn, "utilities": eq[:120] or "資料で確認",
             "hazard": "資料で確認", "access": f.get("交通", "")[:80], "eye": eye, "ease": ease, "ease_note": easen,
             "beams": "", "land_note": "", "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(pid, {}).get("lat"), old.get(pid, {}).get("lng")
        props.append(p)
        phs["props"][pid] = {"images": [{"url": u, "caption": ""} for u in vb.photos(rec)],
                             "credit": f"写真：{bank}の物件情報", "credit_url": url, "geo_q": p["geo_q"]}
        n += 1
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("nara", n)


if __name__ == "__main__":
    main()
