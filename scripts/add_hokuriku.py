"""富山県と石川県の古民家を足す（12/20 の毎日2県）。
富山：氷見市（himi-akiya.net、市の氷見市IJU応援センター）2件、砺波市（となみ暮らし、市の空き家・空き地情報バンク）2件、
高岡市（市の空き家情報バンク、物件資料PDF）1件、小矢部市（市の空き家情報バンク、物件詳細PDF）3件。
石川：県の「いしかわ空き家情報ナビ」（各市町の登録物件をまとめた県のサイト）から宝達志水町1件・かほく市1件。
値は data/raw/banks/*.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
  python3 scripts/add_hokuriku.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
C = "2026-12-20"
Z = lambda s: unicodedata.normalize("NFKC", s)
HM = "https://himi-akiya.net/wp/wp-content/uploads/"
TN = "https://www.tonami-life.net/wp-content/uploads/"
OY = "https://www.city.oyabe.toyama.jp/_res/projects/default_project/_page_/001/004/072/"
OY_LIST = "https://www.city.oyabe.toyama.jp/ijyu/1001572/1003141/1004072.html"
NAVI = "https://iju.ishikawa.jp/akiya/img.php?ak_id="

TOY = "富山県"
ISH = "石川県"
HIMI = dict(pref=TOY, muni="氷見市", src="tm_himi", office="氷見市IJU応援センター・みらいエンジン（物件オーナー・仲介業者に取り次ぐ）", tel="0766-54-0445")
TONA = dict(pref=TOY, muni="砺波市", src="tm_tonami", office="砺波市 市民生活課 となみ暮らし推進班", tel="0763-33-1172")
TAKA = dict(pref=TOY, muni="高岡市", src="tm_takaoka", office="株式会社ことぶき不動産（ハウスドゥ高岡野村）", tel="0766-23-2030")
OYA = dict(pref=TOY, muni="小矢部市", src="tm_oyabe", office="小矢部市 定住支援課", tel="0766-67-1760")


def himi(folder, names, plan):
    return [{"url": HM + folder + n, "caption": ""} for n in names] + [{"url": HM + plan, "caption": "間取り図（元の掲載）", "plan": True}]


def tona(folder, names, plan):
    return [{"url": TN + folder + n, "caption": ""} for n in names] + [{"url": TN + folder + plan, "caption": "間取り図（元の掲載）", "plan": True}]


def navi(ak):
    return [{"url": f"{NAVI}{ak}&f=shashin_o{i}", "caption": ""} for i in range(10)] + [{"url": f"{NAVI}{ak}&f=madori_o", "caption": "間取り図（元の掲載）", "plan": True}]


T1308 = ["24af2ffae8c86923c1ba1c15036cdf27.jpg", "2bdea9ece78675249c7b962efd5d8f64.jpg", "b09f4a81b686a729697b75373c0335a5.jpg", "ec971ab17945d56b5ad7f5b7869aa3b9.jpg",
         "6f82a5a98871ce2cd25796964827d2c3.jpg", "d3531f128264409fc6424578af3eed30.jpg", "29317e5ccf49f15f5ce735da7f2f641a.jpg", "f7a9b20770d32c0ee998ebf66d086e83.jpg",
         "1595e7c667581b679afdc752197e88ed.jpg", "48deada466fd940c586059d52f965c5d.jpg", "5e9250a0a6b9af5f4195b3007aecd086.jpg"]
T1128 = ["24af2ffae8c86923c1ba1c15036cdf27-2.jpg", "2bdea9ece78675249c7b962efd5d8f64-2.jpg", "98765d54d7cc12e7e465cef3ba1d3e7a-1.jpg", "5824f3dcb56be7be5d731d2c81813039.jpg",
         "bd804f8945d1205c3935cf89019c9a99-1.jpg", "766577cc9041f010d5b47c7e52a31b56-1.jpg", "e12c23aa0265f7333e828104bca6e638.jpg", "68f8697c8c949b11fe950d5d55347409-1.jpg",
         "77d6fd6ca3876a801783b35e42550c12.jpg", "26e0584ff6ea91e22317861e98a5d8a2.jpg", "7f8bab8a52e8d46d33195ced8f9fecb6.jpg", "6502e702671afa89925a90dae3763abb.jpg",
         "2a11121aa60d7e9a53623ff908e7307e.jpg", "2e61e7bb014642b3612b0f82539d50e5.jpg", "0e9c42a7659e1be0863a7190ef96b759.jpg", "f5ba2759244abbc4167b204fc59e3f09.jpg"]
H8622 = [f"DSC{n}-scaled.jpg" for n in ["7991", "7994", "7995", "7996-HDR", "7998", "8001", "8002", "8004", "8005", "8006", "8007", "8008", "8009", "8010", "8012",
                                       "8013", "8017", "8018", "8019", "8038"]]
H9896 = [f"DSC{n}-scaled.jpg" for n in ["9069", "9128", "9130", "9131", "9145", "9134", "9133", "9132", "9135", "9136", "9137", "9138", "9139"]]

P = [
 dict(HIMI, key="/property/8622/", no="物件番号472", id="toyama-himi-472", place="窪", deal="売買", price=680, price_text="680万円",
      built="1922年（大正11年）", year=1922, fa=316.54, la=1380.9, cond=2, cnote="掲載の補修状況は「井戸使用の場合はポンプ新設の必要あり」。上下水道はつながっていない",
      structure="木造瓦葺2階建", util="電気、井戸（上水道・下水道は未接続）、ガスコンロ、水洗トイレ（洋式）、風呂（ガスボイラー）", annex="納屋2棟、畑290㎡、駐車場3台以上",
      access="松田江浜まで約300m、スーパーまで車で5分（市の掲載による）", land_note="上水道・下水道が接続されていない。敷地が広いので引き込みに通常より費用がかかる（市の掲載による）",
      must=["316.54", "1380.9", "680万円", "1922年築", "物件番号472", "納屋2棟+畑290㎡"], setting="field", snote="窪の田園。渚100選の松田江浜まで約300m",
      feats=["大正11年の木造瓦葺2階建て", "太い梁と桁、意匠のある建具", "納屋2棟と畑290㎡つき"],
      eye="1922年の家で、玄関の正面の部屋は太い梁と桁がそのまま見える。建具はどれも手の込んだもので、部屋ごとに天井の仕上げが違う。縁側の内側に土間があり、庭とつながる。海まで300m、納屋が2棟と畑。上下水道がつながっていないので、引き込みの見積もりを先に取ってから値段を考えること。",
      imgs=himi("2025/06/", H8622, "2025/05/74dbdbf48f95fa37d1cc607ba639e0ed.jpg")),
 dict(HIMI, key="/property/9896/", no="物件番号525", id="toyama-himi-525", place="中央町", deal="売買", price=1000, price_text="1,000万円",
      built="1948年（昭和23年）", year=1948, fa=299.89, la=319.52, cond=1, cnote="掲載の補修状況は「リフォーム済み」", structure="木造瓦葺2階建",
      util="上水道、ガスコンロ、水洗トイレ（洋式）、風呂", annex="土蔵、庭、駐車場3台", access="氷見漁港のある氷見のまちなか（市の掲載による）",
      land_note="建物内の家具家電は使ってよい（市の掲載による）",
      must=["299.89", "319.52", "1000万円", "1948年築", "物件番号525", "リフォーム済み"], setting="town", snote="氷見のまちなか、中央町。漁港と商店街の近く",
      feats=["昭和23年の家、住まいはリフォーム済み", "太い梁を残す土蔵", "まちなかで車3台"],
      eye="1948年の家で、住む部分は赤いアイランドキッチンまで入れて今の暮らしに直してある。古いのは奥の土蔵で、太い梁が残る。蔵を作業場や店にする使い方を考える人向け。まちなかで車が3〜4台置ける家は珍しい。土蔵は手入れが要ると書かれているので、壁と屋根の傷みを見学で見ること。",
      imgs=himi("2026/08/", H9896, "2026/08/2af81e7a4c767930935a346a4c82aadf-scaled.jpg")),
 dict(TONA, key="/archives/15308", no="物件番号670", id="toyama-tonami-670", place="庄川町金屋", deal="売買", price=1470, price_text="1,470万円",
      built="1927年（昭和2年）", year=1927, fa=352.5, la=938.47, cond=1, cnote="掲載の補修の要否は「補修不要」", structure="木造", rooms="10DK",
      util="記載なし（登録カードで確認）", annex="土蔵、納屋、車庫、庭園、駐車場4台（屋根あり）",
      access="庄川小学校まで約400m、庄川中学校まで約850m", land_note="平成27年3月ごろから空き家。仲介は小西不動産株式会社 0763-82-0755（市の掲載による）",
      must=["352.50", "938.47", "1470万円", "昭和2年", "物件番号670", "補修不要"], setting="town", snote="庄川町金屋の住宅街。前の道に消雪パイプ",
      feats=["昭和2年の旧家屋敷、10DK", "土蔵・納屋・庭園つき", "補修不要とされている"],
      eye="昭和2年の旧家の屋敷で、1階に6部屋、2階に4部屋。敷地には土蔵と納屋と車庫と庭園がそろう。補修は不要とされていて、すぐ住める状態から手を入れていける。屋根つきで車4台。庭園の手入れは毎年かかるので、維持の手間まで含めて考えること。",
      imgs=tona("2026/12/", T1308, "7b7f3ad3c089cdecf9f22fe20f4a8785.jpg")),
 dict(TONA, key="/archives/15128", no="物件番号1344", id="toyama-tonami-1344", place="太田", deal="賃貸", price=None, price_text="賃貸 月10万円（法人は月20万円）",
      built="1911年（明治44年）", year=1911, fa=196.69, la=1250.81, cond=1, cnote="掲載の補修の要否は「補修不要」", structure="木造", rooms="6SDK",
      util="記載なし（登録カードで確認）", annex="小屋裏収納、囲炉裏、庭、駐車場10台",
      access="太田郵便局まで約0.2km、太田認定こども園まで約0.6km", land_note="住まいとしてだけでなく、地域にも開かれた場所として使ってほしいと所有者が望んでいる（市の掲載による）",
      must=["196.69", "1250.81", "10万円／月", "明治44年", "物件番号1344", "20万円／月"], setting="field", snote="太田の散居村。屋敷林に囲まれた家が田んぼに点在する",
      feats=["明治44年のアズマダチ", "ワクノウチ造りの広間と囲炉裏", "賃貸 月10万円"],
      eye="明治44年のアズマダチで、広間は太い柱と梁を井桁に組んだワクノウチ造り。板間には囲炉裏がある。散居村の家を借りて使える数少ない例。所有者は地域に開いた使い方を望んでいるので、店や集まりの場にしたい人が話を持ち込む先になる。法人だと月20万円。",
      imgs=tona("2026/10/", T1128, "7b7f3ad3c089cdecf9f22fe20f4a8785-2.jpg")),
 dict(TAKA, key="/436/20261202094120031.pdf", no="No.542", id="toyama-takaoka-542", place="金屋町", deal="売買", price=90, price_text="90万円",
      built="1908年（明治41年）", year=1908, fa=266.29, la=215.23, cond=3, cnote="水回りは2016年に浴室・トイレを直してある。現況有姿の売買で、残置物の処分は買主",
      structure="木造2階建", rooms="9K", util="上水道、下水道、電気、システムキッチン、給湯、ユニットバス、温水洗浄便座、エアコン", annex="庭、駐車場1台",
      access="高岡駅からバス6分「金屋」停から徒歩6分（約480m）、高岡西部小学校まで約220m", land_note="建ぺい率超過あり。準防火地域。前の道は幅約4.6mで融雪装置つき（市の空き家情報バンクの物件資料による）",
      must=["266.29", "215.23", "90", "1908年", "9K", "金屋町9-7"], setting="town", snote="鋳物の町、高岡の金屋町。千本格子の町並みの通り",
      feats=["明治41年の町家、9K", "鋳物師の町・金屋町", "90万円"],
      eye="明治41年の町家が、鋳物の町として知られる金屋町に90万円で出ている。1階の和室には昔の木部と建具が残り、2階にも広い和室がある。浴室とトイレは2016年に直してある。建ぺい率を超えているので、建て替えずに今の家を直して使う前提で見ること。",
      list_url="https://www.city.takaoka.toyama.jp/cgi-bin/recruit.php/1/list",
      pdf_photos=True, plan_nums=[0]),
 dict(OYA, key="/350syousai.pdf", no="No.350", id="toyama-oyabe-350", place="埴生", deal="売買", price=180, price_text="180万円",
      built="1930年（昭和5年）", year=1930, fa=197.51, la=719.96, cond=2, cnote="掲載の修繕の必要性は「給湯器交換」", structure="木造", rooms="1階6部屋・2階6部屋",
      util="電気、上水道、水洗トイレ、風呂", annex="納屋、庭、畑（69.87坪）、駐車場2台",
      access="あいの風とやま鉄道 石動駅まで約1,800m、市営バス「埴生北」まで約600m", land_note="農地つきのため、農地法3条の許可を得てから引き渡し（費用は買主）（市の物件詳細による）",
      must=["197.51㎡", "719.96㎡", "180万円", "昭和5年", "No350", "農地付き"], setting="village", snote="埴生の集落。石動駅まで約1.8km",
      feats=["昭和5年の家、12部屋", "納屋と畑つき", "180万円"],
      eye="昭和5年の家で、1階と2階に6部屋ずつある。修繕で書かれているのは給湯器の交換だけ。納屋と畑70坪がつき、裏手から畑に車で入れる。畑を一緒に買うので、農地法の許可が下りてからの引き渡しになる。許可には農業をする計画が要るので、市に段取りを聞いておくこと。",
      list_url=OY_LIST, pdf_photos=True, plan_nums=[1]),
 dict(OYA, key="/337.syousai.pdf", no="No.337", id="toyama-oyabe-337", place="清沢", deal="売買", price=280, price_text="280万円",
      built="1934年（昭和9年）", year=1934, fa=166.1, la=336.2, cond=2, cnote="修繕の必要性は物件詳細で確認", structure="木造瓦葺2階建", rooms="1階6部屋・2階5部屋",
      util="電気、上水道、風呂", annex="庭",
      access="加越能バス「津沢町」まで約180m、あいの風とやま鉄道 石動駅まで約7.4km", land_note="地目は宅地と田（市の物件詳細による）",
      must=["166.1㎡", "336.2㎡", "280万円", "昭和9年", "No.337", "木造瓦葺２階建"], setting="town", snote="清沢。津沢の町なかに近い",
      feats=["昭和9年の木造瓦葺2階建て", "11部屋", "280万円"],
      eye="昭和9年の木造瓦葺の2階建てで、1階に6部屋、2階に5部屋。写真には板張りの長い廊下と、古い建具の和室が写っている。津沢の町なかでバス停まで180m、小学校も近い。トイレの形式は詳細に印がないので、汲み取りか水洗かを先に聞くこと。",
      list_url=OY_LIST, pdf_photos=True, plan_nums=[1]),
 dict(OYA, key="/no.108.pdf", no="No.108", id="toyama-oyabe-108", place="小矢部町", deal="売買", price=650, price_text="650万円",
      built="1950年（昭和25年）9月", year=1950, fa=104.78, la=244.2, cond=2, cnote="修繕の必要性は物件詳細で確認", structure="木造瓦葺2階建て", rooms="1階2部屋・2階2部屋",
      util="電気、上水道、下水道、水洗トイレ、風呂", annex="庭、駐車場2台",
      access="あいの風とやま鉄道 石動駅まで約700m、加越能バス「市役所前」まで約110m", land_note="リフォームや解体などの工事は売主に頼むことが条件。店舗に使う場合は市の補助制度あり（市の物件詳細による）",
      must=["104.78㎡", "244.20㎡", "650万円", "昭和25年9月", "小矢部町1038", "木造瓦葺２階建て"], setting="town", snote="石動の町なか、市役所の近く",
      feats=["昭和25年の木造瓦葺2階建て", "石動駅まで約700m", "店にすると市の補助あり"],
      eye="昭和25年の家が石動駅から700m、市役所前のバス停から110mの町なかにある。部屋は上下2つずつと小ぶりで、下水道につながっている。店にすると市の補助が使える。工事は売主に頼むのが条件なので、自分の工務店で直したい人には向かない。",
      list_url=OY_LIST, pdf_photos=True, plan_nums=[1]),
 dict(pref=ISH, muni="宝達志水町", src="is_navi", office="宝達志水町 企画情報課", tel="0767-29-8230", key="ak_id=1365", no="物件番号17216068", id="ishikawa-hodatsushimizu-1365",
      place="荻市", deal="売買", price=100, price_text="100万円", built="1930年（昭和5年）、1974年改修", year=1930, fa=157.44, la=263.05, cond=3,
      cnote="掲載の補修の必要性は「大幅な補修が必要」（屋根、外壁の一部、ボイラーなど）", structure="木造二階", rooms="7DK",
      util="プロパンガス、灯油風呂、水洗トイレ、上水道（下水道は接続工事が必要）", annex="庭、家屋裏の納屋跡を駐車場に",
      access="宝達志水病院まで1km圏内、志桜小学校まで1km圏内、敷浪駅まで3km以上", land_note="下水道未接続で接続工事が必要（100万円以上）。床の全体にへこみがある（県の空き家情報ナビによる）",
      must=["157.44", "263.05", "1000000円", "1930年", "17216068", "大幅な補修が必要"], setting="village", snote="荻市の集落。役場と病院が1km圏内",
      feats=["昭和5年の7DK", "家財撤去済み", "100万円"],
      eye="1930年の家で、昭和39年と49年に増築してある。家財は片づいていて、町はDIY向きと書いている。屋根と外壁の一部、ボイラー、水回りに手が要り、床は全体にへこみがある。下水道の接続工事だけで100万円を超えるので、建物の値段と同じくらいを最初の工事に見ておくこと。",
      imgs=navi(1365)),
 dict(pref=ISH, muni="かほく市", src="is_navi", office="長柄不動産（仲介業者）", tel="076-281-3331", key="ak_id=1490", no="物件番号17209048", id="ishikawa-kahoku-1490",
      place="高松", deal="売買", price=400, price_text="400万円", built="1944年（昭和19年）", year=1944, fa=145.44, la=434.19, cond=3,
      cnote="掲載の補修の必要性は「大幅な補修が必要」（床、水回り等）", structure="木造二階", rooms="7DK",
      util="電気風呂、水洗トイレ、上水道、下水道接続済", annex="石材庭園、物置、駐車場4台",
      access="高松駅まで3km圏内、高松小学校・高松中学校まで1km圏内", land_note="",
      must=["145.44", "434.19", "4000000円", "1944年", "17209048", "石材庭園"], setting="town", snote="高松の町。小中学校まで1km圏内",
      feats=["昭和19年の7DK", "裏庭に石の庭園", "400万円"],
      eye="1944年の2階建てで、裏庭に石を組んだ庭園がある。床と水回りは大きく直す必要があると書かれている。下水道はつながっていて、車は4台置ける。小中学校が1km圏内。床を張り直すついでに、梁と柱の傷みも一緒に見てもらうこと。",
      imgs=navi(1490)),
]

SRC = {"tm_himi": "tm_himi", "tm_tonami": "tm_tonami2", "tm_takaoka": "tm_takaoka2", "tm_oyabe": "tm_oyabe2", "is_navi": "is_navi_ids"}
CREDIT = {"tm_himi": "himi-akiya.net（氷見市IJU応援センター）", "tm_tonami": "やっぱり砺波で暮らそう（砺波市）", "tm_takaoka": "高岡市 空き家情報バンク",
          "tm_oyabe": "小矢部市 空き家情報バンク", "is_navi": "いしかわ空き家情報ナビ（石川県）"}


def raw(src, key):
    d = json.loads((RAW / f"{SRC[src]}.json").read_text(encoding="utf-8"))
    for r in d["details"]:
        if r["url"].endswith(key):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    for k in ("fa", "la"):
        if q.get(k):
            assert f'{q[k]:.2f}'.rstrip("0").rstrip(".") in bz, (q["id"], k)


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = raw(q["src"], q["key"])
        check(q, r["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": q["pref"] + q["muni"] + place, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q.get("structure", "木造"), "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q.get("rooms", ""),
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if r["url"].lower().endswith(".pdf"):
            p["pdf"] = r["url"]
        if q.get("list_url"):
            p["list_url"] = q["list_url"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if q.get("pdf_photos"):
            ph = {"pdf": r["url"], "plan_pages": [r["url"]], "plan_page_nums": q["plan_nums"]}
        else:
            ph = {"images": q["imgs"]}
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の物件資料", credit_url=r["url"], geo_q=p["geo_q"])
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("hokuriku", len(P))


if __name__ == "__main__":
    main()
