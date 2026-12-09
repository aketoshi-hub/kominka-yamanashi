"""岡山県の古民家その2（久米南町の移住サイト物件情報・井原市の空き家バンク「井原Life」）を足す。
data/raw/banks/{kumenan,ibara}.json（collect_banks.py）の物件ページから数字を写し、見立ては手で書いた。
久米南町は「申込受付中」「申し込み受付中」だけ。井原市は受付状況の欄がないので、一覧に載っているものを受付中とみなす。
  python3 scripts/add_okayama2.py
"""
import json, re, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "岡山県"
C = "2026-12-10"
K = "https://www.town.kumenan.lg.jp/iju/property/"
I = "https://ibaragurashi.jp/house-detail/akiya/"
# 物件番号: (setting, setting_note, cond, cond_note, ease, ease_note, features, eye)
KU = {
 "185": ("town", "下弓削、役場のある町の中心に近い", 2, "登録に傷みの記載なし。見学で確かめる", 3, "町の中心に近い",
   ["1940年の木造住宅、延床136㎡", "敷地355㎡、駐車1台", "430万円"],
   "1940年の木造で、役場のある下弓削の中心に近い。久米南町の古い家のなかでは町の便がいちばんいい場所にある。設備や傷みは登録に書かれていないので、見学で水まわりと屋根を先に見ること。"),
 "176": ("village", "下籾、山あいの集落", 2, "登録に傷みの記載なし。見学で確かめる", 3, "180万円",
   ["1940年の木造住宅、延床120㎡", "敷地748㎡", "180万円"],
   "1940年の木造住宅で180万円。下籾の山あいにあり、敷地は748㎡とゆったりしている。建物の状態は書かれていないので、値段の安さに飛びつく前に床下と屋根を見ておきたい。"),
 "015": ("village", "下籾、山あいの集落", 2, "登録に傷みの記載なし。見学で確かめる", 2, "農地・山林つき",
   ["1940年の木造住宅、延床169㎡", "農地・山林つき、敷地819㎡", "320万円"],
   "1940年の木造住宅に、農地と山林がつく。延床169㎡と部屋に余裕がある。山の手入れや畑まで暮らしに入れたい人の家で、引き継ぐ土地の範囲は窓口で先に確かめること。"),
 "174": ("village", "北庄、山あいの集落", 2, "登録に傷みの記載なし。見学で確かめる", 3, "6DK",
   ["1950年の木造住宅、6DK", "延床133㎡、敷地606㎡", "250万円"],
   "1950年の木造で6DK、250万円。北庄の山あいにある。部屋数が多いので、続き間を残すか壁を抜くかで改修の方向が分かれる家。"),
 "145": ("field", "南庄、農地に囲まれた集落", 0, "大規模な改修済み（登録の記載）", 4, "改修済み",
   ["昭和25年ごろの古民家、10DK", "大規模改修済み、トイレは水洗", "農地・物置つき、250万円"],
   "昭和25年ごろの古民家で、大規模な改修が済んでいる。10DKと部屋が多く、トイレは水洗、農地と物置もつく。250万円。直す手間をかけずに農のある暮らしを始めたい人にまず見てほしい家。"),
 "169": ("town", "塩之内、町の中心に近い", 2, "登録に傷みの記載なし。見学で確かめる", 3, "町の中心に近い",
   ["1950年の木造住宅、6K", "延床114㎡、敷地584㎡", "400万円"],
   "1950年の木造で6K。町の中心に近い塩之内にある。敷地は584㎡で、庭や畑に使える余白がある。"),
 "166": ("town", "南庄、国道に近い", 2, "登録に傷みの記載なし。見学で確かめる", 3, "延床183㎡",
   ["1950年の木造住宅、7DK", "延床183㎡、敷地536㎡", "300万円"],
   "1950年の木造で、延床183㎡と大きい。国道に近く、車での行き来が楽。7DKの部屋数は、家族で住むか、一部を仕事場に回すかで生きてくる。"),
 "162": ("village", "南畑、山あいの集落", 2, "登録に傷みの記載なし。見学で確かめる", 3, "小ぶり",
   ["1950年の木造住宅、5SK", "延床80㎡、敷地786㎡", "250万円"],
   "1950年の木造で延床80㎡、古民家としては小ぶり。そのぶん直す範囲が読みやすい。敷地は786㎡あり、山あいの南畑で畑を広げられる。"),
}
IB = {
 "B0190": ("village", "芳井町下鴫、山あいの農村", 1, "補修不要（登録の記載）", 3, "蔵・離れつき",
   ["大正4年の木造2階建て", "離れ・蔵・農機具小屋、田1,900㎡・畑200㎡", "198万円"],
   "大正4年の2階建てに、離れと蔵、農機具小屋がつく。補修は不要と書かれ、田と畑もある。198万円。屋敷の構えがそのまま残っているので、蔵の使い道まで含めて考えたい。"),
 "B0226": ("village", "芳井町吉井、保育園まで1km", 3, "大規模な補修が必要（登録の記載）", 2, "大規模な補修",
   ["昭和8年の木造2階建て", "畑500㎡・倉庫2棟、農地や山林も", "180万円"],
   "昭和8年の2階建てで180万円。大規模な補修が要ると書かれている。下水道につなげられるので、水まわりを入れ替える改修はしやすい。倉庫が2棟と裏の畑がつく。"),
 "B0317": ("village", "芳井町東三原、郵便局まで1km", 2, "小規模な補修が必要（登録の記載）", 3, "小規模な補修",
   ["築96年の木造2階建て", "物置つき", "198万円"],
   "築96年の2階建てで198万円。直すのは小規模と書かれている。芳井の山あいで、支所まで車で20分ほど。手の入れ方を自分で決めたい人が、予算を抑えて始められる家。"),
 "B0313": ("town", "西江原町、中学校・スーパーまで1km圏", 2, "小規模な補修が必要。離れ・物置は未登記（登録の記載）", 3, "離れ・物置つき",
   ["昭和20年の木造平屋（昭和54年に増築）", "2階建ての離れと平屋の物置", "590万円"],
   "昭和20年の平屋を昭和54年に増築した家。2階建ての離れと物置がつき、スーパーも中学校も1km圏内。古い部分と増築部分の境目をどう扱うかが、改修の最初の判断になる。"),
 "B0312": ("town", "東江原町、駅まで1km圏", 3, "大規模な補修が必要。建物は未登記（登録の記載）", 2, "大規模な補修",
   ["昭和24年の木造瓦葺き2階建て", "駅・郵便局まで1km圏", "価格は要相談"],
   "昭和24年の瓦葺き2階建て。大規模な補修が要り、建物は未登記と書かれている。駅まで1km圏で暮らしの便はいい。登記の段取りを含めて、窓口と値段の相談から入る家。"),
 "B0309": ("town", "東江原町、小学校まで1km圏", 1, "給湯設備に小規模な補修が必要（登録の記載）", 3, "納屋・井戸つき",
   ["築約120年の木造平屋、中二階あり", "納屋・井戸つき", "700万円"],
   "築120年ほどの平屋に中二階があり、納屋と井戸が残る。直すのは給湯設備くらいと書かれている。家のまわりの畑や原野もまとめて売りたいとのこと。"),
 "B0186": ("town", "東江原町、保育園まで1km", 3, "大規模な補修が必要（登録の記載）", 2, "大規模な補修",
   ["昭和22年の木造2階建て", "倉庫つき", "200万円"],
   "昭和22年の2階建てに倉庫がつき、200万円。大規模な補修が要ると書かれている。保育園も中学校も近く、子育てしながら直していく家族に向く場所。"),
 "B0239": ("town", "井原町、市の中心で病院・小学校がすぐ", 1, "補修不要。下水道・水洗（登録の記載）", 4, "すぐ住める",
   ["昭和6年の木造2階建て", "賃貸 月5万円、下水道・水洗", "駐車場なし、1階に貸せない部分あり"],
   "昭和6年の2階建てを月5万円で借りられる。補修は不要で、下水道の水洗。市の中心で小学校も病院も歩いて行ける。駐車場がなく、1階に貸せない部分があるので、間取りは見学で確かめること。"),
 "B0263": ("village", "美星町明治、星空で知られる高原", 3, "大規模な補修が必要（登録の記載）", 2, "農地と一括",
   ["大正8年の木造2階建て", "2階建て倉庫、田1,400㎡・畑200㎡", "250万円（農地と一括）"],
   "大正8年の2階建てに、2階建ての倉庫と田畑がつく。星空で知られる美星の高原にある。大規模な補修が要り、農地と一括の売却。腰を据えて家と田畑を引き受ける人のための物件。"),
 "B0259": ("town", "西江原町、スーパーまで700m", 1, "補修不要。告知事項あり（登録の記載）", 3, "離れ・駐車4台",
   ["昭和10年の木造2階建て", "離れ、駐車場4台", "250万円"],
   "昭和10年の2階建てに離れがつき、駐車場は4台。補修は不要と書かれ、スーパーまで700mと便もいい。告知事項ありと書かれているので、中身は窓口で先に聞いておくこと。"),
}


def sq(s):
    m = re.search(r"([\d,.]+)\s*平方メートル", s or "")
    return float(m.group(1).replace(",", "")) if m else None


def field(b, k, nxt):
    m = re.search(re.escape(k) + r" (.*?) (?:" + "|".join(map(re.escape, nxt)) + ") ", b)
    return m.group(1).strip() if m else ""


def kumenan(raw, old, props, phs):
    n = 0
    for r in raw["details"]:
        no = r["url"].rsplit("/", 1)[1].replace(".html", "")
        if no not in KU:
            continue
        st, stn, cond, condn, ease, easen, feats, eye = KU[no]
        b = re.sub(r"\s+", " ", r["body"])
        if not re.search(r"物件情報詳細 売買 \d+ \S+ 申し?込み?受付中", b):
            print("skip", no); continue
        place = field(b, "所在地", ["区分"]).replace("久米南町", "")
        yt = field(b, "築年数", ["利用状況"])
        y = int(re.search(r"\d{4}", yt).group()) if re.search(r"\d{4}", yt) else (1950 if "昭和25" in yt else None)
        price = field(b, "価格", ["構造"])
        pv = float(re.search(r"[\d,]+", price).group().replace(",", ""))
        rooms = field(b, "間取り", ["敷地面積"])
        util = "、".join(f"{k}：{field(b, k, [n2])}" for k, n2 in (("上水道", "電気"), ("トイレ", "下水道")) if field(b, k, [n2]))
        pid = f"okayama-kumenan-{no}"
        url = K + no + ".html"
        p = {"id": pid, "pref": PREF, "muni": "久米南町", "place": place, "geo_q": f"岡山県久米郡久米南町{place}",
             "src": "okayama_kumenan", "src_no": f"物件番号{int(no)}", "url": url, "office": "久米南町役場（移住・定住の相談窓口）", "tel": "086-728-2111",
             "deal": "売買", "price": pv, "price_text": f"{pv:,.0f}万円", "built": yt.replace("頃", "ごろ"), "year": y,
             "structure": field(b, "構造", ["間取り"]), "roof": "", "floors": "",
             "floor_area": sq(field(b, "延べ床面積", ["築年数"])), "land_area": sq(field(b, "敷地面積", ["延べ床面積"])),
             "rooms": "" if rooms.startswith("敷地") else rooms, "annex": field(b, "付属物件", ["駐車場"])[:100],
             "cond": cond, "cond_note": condn, "features": feats, "setting": st, "setting_note": stn,
             "utilities": util or "資料で確認", "hazard": "資料で確認", "access": "",
             "eye": eye, "ease": ease, "ease_note": easen, "beams": "", "land_note": "", "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(pid, {}).get("lat"), old.get(pid, {}).get("lng")
        props.append(p)
        imgs = [u for u in r["imgs"] if "/property/images/" in u]
        phs["props"][pid] = {"images": [{"url": u, "caption": ""} for u in imgs],
                             "credit": "写真：久米南町 移住ノススメの物件情報", "credit_url": url, "geo_q": p["geo_q"]}
        n += 1
    return n


def ibara(raw, old, props, phs):
    cnt = collections.Counter(i for r in raw["details"] for i in set(r["imgs"]))
    n = 0
    for r in raw["details"]:
        b = re.sub(r"\s+", " ", r["body"])
        m = re.search(r"登録No\.(\S+)", b)
        if not m or m.group(1) not in IB:
            continue
        no = m.group(1)
        st, stn, cond, condn, ease, easen, feats, eye = IB[no]
        addr = field(b, "所在地", ["価格"])
        if not addr.startswith("井原市"):
            addr = "井原市" + addr
        price = field(b, "価格", ["空き家", "空き屋"])
        rent = re.search(r"月額([\d,]+)万円", price)
        sale = re.search(r"^([\d,]+)万", price)
        pv = float(sale.group(1).replace(",", "")) if sale else None
        if rent:
            pt, deal = f"賃貸 月{int(rent.group(1)) * 10000:,}円", "賃貸"
        elif sale:
            pt, deal = f"{pv:,.0f}万円" + ("（農地と一括）" if no == "B0263" else ""), "売買"
        else:
            pt, deal = "価格は要相談", "売買"
        yt = field(b, "築年数", ["物件の設備"])
        y = {"B0190": 1915, "B0226": 1933, "B0317": 1930, "B0313": 1945, "B0312": 1949, "B0309": None,
             "B0186": 1947, "B0239": 1931, "B0263": 1919, "B0259": 1935}[no]
        built = {"B0317": "築96年（登録の記載）", "B0309": "築約120年（登録の記載、建築年は不詳）"}.get(no, yt.replace("S２２年築", "昭和22年築"))
        struct = field(b, "建築構造", ["付帯施設"])
        eq = field(b, "物件の設備", ["補修"])
        pid = f"okayama-ibara-{no.lower()}"
        url = r["url"]
        p = {"id": pid, "pref": PREF, "muni": "井原市", "place": addr.replace("井原市", "", 1), "geo_q": f"岡山県{addr}",
             "src": "okayama_ibara", "src_no": f"登録No.{no}", "url": url, "office": "井原市 総合政策部 企画振興課", "tel": "0866-62-9521",
             "deal": deal, "price": pv, "price_text": pt, "built": built, "year": y,
             "structure": struct, "roof": "瓦" if "瓦" in struct else "", "floors": "平屋" if "平屋" in struct else ("2階建て" if re.search(r"[2２]階", struct) else ""),
             "floor_area": None, "land_area": None, "rooms": "", "annex": field(b, "付帯施設", ["築年数"])[:100],
             "cond": cond, "cond_note": condn, "features": feats, "setting": st, "setting_note": stn,
             "utilities": eq.replace(" ", "、")[:120] or "資料で確認", "hazard": "資料で確認", "access": "",
             "eye": eye, "ease": ease, "ease_note": easen, "beams": "", "land_note": "", "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(pid, {}).get("lat"), old.get(pid, {}).get("lng")
        props.append(p)
        imgs = [u for u in r["imgs"] if "/upload/" in u and cnt[u] == 1]
        phs["props"][pid] = {"images": [{"url": u, "caption": ""} for u in imgs],
                             "credit": "写真：井原市 空き家・空き農地バンク（井原Life）の物件情報", "credit_url": url, "geo_q": p["geo_q"]}
        n += 1
    return n


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    mine = lambda i: i.startswith(("okayama-kumenan-", "okayama-ibara-"))
    old = {p["id"]: p for p in allp if mine(p["id"])}
    props = [p for p in allp if not mine(p["id"])]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not mine(k)}
    a = kumenan(json.loads((RAW / "kumenan.json").read_text(encoding="utf-8")), old, props, phs)
    b = ibara(json.loads((RAW / "ibara.json").read_text(encoding="utf-8")), old, props, phs)
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("kumenan", a, "ibara", b)


if __name__ == "__main__":
    main()
