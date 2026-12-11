"""兵庫県の古民家を properties.json と photo_sources.json に足す（第1弾：養父市・朝来市）。
兵庫県は県のページに市町の空き家バンクの一覧がないので、県の「市町空き家担当窓口」の市町ごとに公式の空き家バンクを探した。
養父市は「やぶ市空き家バンク」（養父市移住サポートセンター）、朝来市は「朝来市空き家バンク」（市役所あさご暮らし応援室）。
表の値は data/raw/banks/hg_yabu.json / hg_asago.json の文字から写し、check() で元の文字に入っているかを確かめる。見立ては手で書いた。
  python3 scripts/add_hyogo.py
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
ERA = {"明治": 1867, "大正": 1911, "昭和": 1925}

YL = ["希望価格", "希望区分", "利用状況", "駐車場", "ポイント", "間取り", "最終更新日", "交通", "所在地", "築年数", "建物種別", "建物構造", "下水道", "宅地面積", "延床面積",
      "修繕必要の有無", "ライフライン", "主要公共機関"]
AL = ["メッセージ", "物件番号", "区分", "所在地", "物件種別", "利用状況", "価格（所有者希望）", "建物", "延べ床面積", "敷地面積", "付帯物件", "設備", "交通", "修繕必要の有無",
      "間取り図", "その他", "物件に関する"]

# 養父市：ページ番号 → 場所の読み、見立て
YABU = {
 "12048": ("village", "八鹿町小佐の今井。八鹿駅まで約6.4km", ["明治24年の木造2階建て", "車庫2台、広い庭", "台所にかまど、120万円"],
  "明治24年の家で、台所にかまどが残る。風呂とトイレはリフォーム済みで、介護用のトイレもある。宅地は1,075㎡と広く、車庫2台のほかに3台ほど置ける。家財は所有者が片付ける。古い骨組みに新しい水回り、この組み合わせを120万円で手に入れられる。"),
 "12018": ("village", "養父市畑の集落。八鹿駅まで約3.1km", ["明治元年の木造3階建て", "庭木は伐採済み", "60万円"],
  "明治元年の木造瓦葺き3階建て。但馬の養蚕農家に多い、上に高い家の形をしている。風呂は灯油で、水道は上水と簡易水道。家具は希望すれば残してもらえる。60万円という値段は、自分の手で直していく前提の数字だと読むこと。"),
 "11914": ("woods", "大屋町若杉の山あい。八鹿駅まで約26km", ["明治元年の3階建て、10年前に全面改装", "厨房とトイレが複数", "1,280万円"],
  "明治元年の3階建てを10年前に全面改装してある。台所とは別に厨房があり、トイレも複数。風呂は灯油と薪の併用で、給湯はエコキュート。宿や食堂を始める人が、改修をほぼ飛ばして入れる家。大屋の奥は雪が深いので、冬の道を見学で確かめること。"),
 "11872": ("village", "養父市万久里。八鹿駅まで約12km", ["明治21年ごろの母屋", "土蔵と倉庫つき", "150万円"],
  "母屋は明治21年ごろの建築で、増改築の跡がある。土蔵と倉庫、庭がつき、車は3台ほど置ける。令和3年まで人が住んでいたので、家の傷みは少ないほうだと読める。農地と山林は別に相談になる。"),
 "10889": ("village", "宮本。全但バス「門野」まで50m", ["明治元年の古民家、水回りはリフォーム済み", "修繕不要と掲載", "ガレージ2台、380万円"],
  "明治元年の古民家に昭和56年の増築。水回りはリフォーム済みで、修繕は不要と書かれている。ガレージ2台と庭があり、バス停まで50m。直す手間をかけずに古民家に住み始めたい人にはここが近道。"),
 "10071": ("woods", "大屋町和田の山あい。八鹿駅まで約24km", ["昭和15年の旧養蚕住宅", "木造3階建て、水回りは2004年ごろ改修", "400万円"],
  "昭和15年の旧養蚕住宅で、3階建て。2022年の秋まで人が住み、きれいに手入れされている。水回りは2004年ごろに直してある。蚕を飼った上の階の広い床をどう使うか、そこで暮らし方が決まる。田畑と山林は必要なら所有者と相談。"),
 "10021": ("village", "八鹿町小佐。八鹿駅まで約7.3km", ["明治40年代の母屋に昭和34年の増築", "家の中から行ける蔵が3棟", "宅地1,367㎡、400万円"],
  "明治40年代の母屋と昭和34年の増築がつながった家で、外に出ずに3棟の蔵へ行ける。宅地は1,367㎡、車は10台ほど置ける。玄関ドア、台所の窓のひび、六畳の床、廊下の天井のしみは直す必要があると書かれている。蔵3棟をどう生かすかで値打ちが変わる。"),
 "8931": ("town", "八鹿の町なか。八鹿駅まで約1.9km、バス停まで徒歩1分", ["昭和9年の木造2階建て", "小中学校が近い", "300万円"],
  "昭和9年の家で、平成5年ごろにリフォームしてある。台所はIH、トイレは水洗の洋式。小中学校に近く、バス停まで歩いて1分。風呂の洗い場のあたりに漏水があると所有者が話している。附属屋も物置に使える。町なかで暮らしながら古い家に手を入れたい人向け。"),
 "8409": ("village", "大屋町樽見の高台。バス停まで約0.4km", ["昭和4年、延床330㎡の大きな家", "高台で見晴らしがいい", "85万円"],
  "昭和4年の延床330㎡。高台に建ち、見晴らしがいい。2階は大幅な修繕、1階も一部の修繕が要り、駐車場はない。トイレはリフォーム済み。85万円で広さと眺めを買い、2階は時間をかけて直す家。"),
 "8216": ("village", "養父市大塚。養父駅まで約2.8km、バス停まで徒歩1分", ["明治元年の古民家と昭和63年の住居", "土間から台所へつながる造り", "庭・畑・土蔵つき、450万円"],
  "明治元年ごろの古民家と、昭和63年の2階建て住居が並んで建つ。古民家は土間の玄関からそのまま台所へつながり、民泊やカフェにも向くと書かれている。庭、畑、土蔵、附属家があり、車は5台ほど置ける。新しいほうに住みながら、古民家を少しずつ開いていける。"),
}

# 朝来市：物件番号 → 見立て
ASAGO = {
 "S3808-417": ("village", "山東町塩田。梁瀬駅まで約3.5km", ["昭和10年の木造2階建て", "延床210㎡、車庫・物置・庭", "270万円"],
  "昭和10年の2階建てで、延床210㎡。上下水道とガス風呂があり、隣の土地に75㎡の駐車場がつく。補修は大幅に要ると書かれている。子育て世帯に勧めている物件で、広い家を家族で少しずつ直していく使い方が合う。"),
 "W3806-404": ("town", "竹田城跡の麓、竹田駅から約0.1km", ["明治34年の家", "竹田駅まで100m", "290万円"],
  "明治34年の家が、竹田城跡の麓、竹田駅から100mの場所にある。延床81㎡と小ぶりで、水洗トイレと上下水道がある。補修は多少。城下町の町並みの中で、宿や店を小さく始めるのに向いた大きさ。"),
 "S3311-234": ("town", "山東町矢名瀬町。梁瀬駅まで約0.5km", ["昭和6年の古民家", "駅・スーパー・病院が1km圏内", "200万円"],
  "昭和6年の家に昭和52年の増築。駅、市の支所、郵便局、スーパー、病院がすべて1km以内にある。令和3年まで人が住んでいた。間取り図は台所から奥のトイレにかけての角度がうまく描けていないと市が断っているので、見学で確かめること。"),
 "W3806-408": ("town", "竹田の城下町。竹田駅から約0.15km", ["大正元年の家、平成19年にリフォーム", "補修は不要と掲載", "車庫・庭・農地つき、800万円"],
  "大正元年の家に昭和46年の増築。平成19年に床、台所、風呂、窓を直していて、補修は不要とされている。竹田駅まで150m。古い城下町に、直す手間をかけずに住める一軒。"),
 "W3607-348": ("village", "和田山町野村。和田山駅まで約3.4km", ["昭和4年の木造2階建て", "農地5,559㎡つき", "100万円"],
  "昭和4年の2階建てに、5,559㎡の農地がつく。農地はできるだけ家と一緒に売りたいと所有者が言っている。補修は大幅に要る。家より田畑が主役になる物件で、農業を始める人が拠点として見る家。"),
 "S3605-333": ("town", "山東町矢名瀬。梁瀬駅まで約0.55km", ["昭和5年の家", "広い土間", "店舗兼住宅に向く、400万円"],
  "昭和5年の家で、広い土間がある。駅から550m、店と住まいを兼ねる使い方を市も勧めている。補修は多少。平成12年から空き家だが、2、3か月に一度は使われている。"),
 "A3607-341": ("village", "朝来市立野。国道沿い、新井駅まで約1km", ["昭和元年の家（課税台帳による）", "国道沿いで車の出入りが楽", "300万円"],
  "課税台帳では昭和元年の家。約20年空き家だが、近くに住む親族が毎日管理している。トイレは汲み取りで、修繕は大幅に要る。国道沿いなので車の出入りは楽。"),
 "A3706-375": ("village", "朝来市羽渕。新井駅まで約1.4km", ["明治36年の家", "こども園・小学校が近い", "250万円（農地をつけて＋30万円）"],
  "明治36年の2階建てで、延床190㎡。こども園と小学校が近い。田2,554㎡と畑166㎡を一緒に買うなら30万円上乗せと書かれている。補修は多少。子どもを育てながら田んぼもやる、その暮らしがそのまま描ける家。"),
 "S3607-344": ("village", "山東町与布土。温泉が近い山あい", ["大正12年の木造2階建て", "近くに温泉", "30万円"],
  "大正12年の2階建てが30万円。上水道と水洗トイレはある。空き家になって約5年、2か月に1度ほど管理されている。残った家財は所有者が片付ける。安く手に入れて、浮いたお金を改修に回せる家。"),
 "W3703-364": ("village", "和田山町土田。和田山駅まで約1.9km", ["昭和5年の家", "農地・山林も一緒に買える", "800万円"],
  "昭和5年の2階建てに、車庫、庭、物置。農地と山林も希望すれば一緒に買える。告知事項がある物件だと市が明記しているので、内容は市に聞いてから判断すること。"),
 "A3709-388": ("village", "朝来市立野。新井駅まで約1km", ["明治9年の平屋（課税台帳による）", "2階に納戸", "130万円"],
  "課税台帳では明治9年の平屋で、2階に納戸がある。延床105㎡と小さめで、上下水道と水洗トイレ、電気給湯の風呂。補修は多少。一人か二人で古い家に暮らすのにちょうどいい大きさ。"),
 "W3707-378": ("town", "和田山の中心。和田山駅まで約0.9km", ["建築年不詳（登記は明治元年）", "延床192㎡の賃貸", "月5万円"],
  "登記では明治元年、実際の建築年はわからない家を月5万円で借りられる。和田山の中心で駅まで900m。浴室に漏水があり、下水は未接続、大幅な修繕が要り、その費用は借り手の負担。借りて直す覚悟がある人に。"),
 "W3509-306": ("village", "和田山町寺内。和田山駅まで約3.3km", ["昭和20年の木造2階建て", "農地726㎡つき", "400万円"],
  "昭和20年の2階建てに、726㎡の農地がつく。こども園と小学校まで歩いて行ける。非水洗のトイレが2か所あり、風呂は使えないので直す必要がある。水回りを入れ直す工事を最初に組むこと。"),
 "I3411-267": ("town", "生野の中心、国道沿い。生野駅まで約0.8km", ["昭和25年の店舗兼住宅", "元は食堂", "300万円"],
  "昭和25年の店舗兼住宅で、売主が住んでいた頃は食堂だった。生野の中心の国道沿いで、駅、スーパー、医院が歩いて行ける。平成17年から放置され、補修は大幅に要る。下水は未接続だが宅マスは設置済み。銀山の町で店を開くための器。"),
 "I3103-149": ("village", "生野町小野。生野駅まで約3.4km", ["昭和元年の平屋、梁と建具に趣", "建物の中にガレージ", "200万円"],
  "昭和元年の平屋に昭和49年の増築。梁や建具に趣があると市が書いている。家の中にコンパクトカーなら入るガレージがある。風呂のボイラーが故障しているので、修理か交換が要る。"),
 "I2810-064": ("village", "生野町新町。バス停から約0.1km", ["昭和元年の木造2階建て", "縁側が気持ちいい", "300万円、賃貸なら月5万円"],
  "昭和元年の2階建てで、縁側が売り。売るなら300万円、貸すなら月5万円。平成12年から空き家で、年に1度掃除されている。修繕は要る。まず借りて住んでみてから買うか決める、という順番が取れる家。"),
 "W3403-239": ("village", "和田山町岡。和田山駅まで約5.6km", ["明治44年の古民家", "ペット可（犬・猫1〜2匹）", "賃貸 月5万円"],
  "明治44年の古民家を月5万円で借りられ、犬か猫を1、2匹なら室内で飼える。オール電化で、トイレは水洗（浄化槽）。1階の杉板の床はシロアリの被害を受けた和室を直したもの。倉庫の一つは所有者が米の保冷に使っている。"),
 "W2909-097": ("woods", "和田山町竹ノ内。裏はすぐ山", ["昭和25年の木造2階建て", "山里の集落", "200万円"],
  "昭和25年の2階建てで、延床237㎡。道路に面しておらず駐車スペースはない。シロアリの跡があり、家のすぐ裏が山。車を置く場所をどう確保するかを、買う前に集落と相談すること。"),
}


YPLAN = {"a819": 2, "a818": 3, "a815": 3, "a814": 2, "a709": 2, "a615": 3, "a614": 3, "a533": 2, "a520": 2, "a514": 2}


def fields(b, labels, start):
    b = re.sub(r"\s+", " ", b)
    b = b[b.find(start):]
    hits, pos = [], 0
    for a in labels:
        i = b.find(" " + a + " ", pos)
        if i < 0:
            continue
        hits.append((a, i + 1))
        pos = i + len(a)
    out = {}
    for n, (a, i) in enumerate(hits):
        j = hits[n + 1][1] if n + 1 < len(hits) else i + 400
        out[a] = b[i + len(a):j].strip()
    return out


def year_of(s):
    s = Z(s)
    m = re.search(r"(明治|大正|昭和)(元|\d+)年", s)
    if not m:
        return None
    return ERA[m.group(1)] + (1 if m.group(2) == "元" else int(m.group(2)))


def num(s):
    m = re.search(r"[\d,]+\.?\d*", Z(s or "").replace(",", ""))
    return float(m.group(0)) if m else None


def cond_of(s):
    return 1 if re.search(r"不要|なし", s) else 3 if "大幅" in s else 2


def check(p, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for k in ("floor_area", "land_area"):
        if p.get(k):
            assert f'{p[k]:.2f}'.rstrip("0").rstrip(".") in bz, (p["id"], k, p[k])
    if p.get("price"):
        assert f"{p['price']:g}万円" in bz, (p["id"], "price")
    assert Z(p["src_no"]).replace("No.", "") in Z(body).replace("－", "-").replace("‐", "-") or Z(p["src_no"]).replace("No.", "") in bz, (p["id"], "no")


def base(**k):
    p = {"id": k["id"], "pref": PREF, "muni": k["muni"], "place": k["place"], "geo_q": k["geo"], "src": k["src"], "src_no": k["no"], "url": k["url"],
         "office": k["office"], "tel": k["tel"], "deal": k["deal"], "price": k["price"], "price_text": k["price_text"], "built": k["built"], "year": k["year"],
         "structure": k.get("structure", "木造"), "roof": "", "floors": "", "floor_area": k["fa"], "land_area": k["la"], "rooms": "", "annex": k.get("annex", ""),
         "cond": k["cond"], "cond_note": k["cnote"], "utilities": k["util"], "setting": k["setting"], "setting_note": k["snote"], "features": k["feats"],
         "eye": k["eye"], "ease": {3: 1, 2: 2, 1: 3}[k["cond"]], "ease_note": k["cnote"], "access": k["access"], "hazard": "資料に記載なし。地図で確認",
         "beams": "", "land_note": k.get("land_note", ""), "law": "", "checked": C}
    return p


def yabu():
    d = json.loads((RAW / "hg_yabu.json").read_text(encoding="utf-8"))
    out = []
    for page, (setting, snote, feats, eye) in YABU.items():
        r = next(x for x in d["details"] if x["url"].rstrip("/").endswith("/" + page))
        f = fields(r["body"], YL, "物件登録番号 ")
        no = Z(re.search(r"物件登録番号\s*([A-ZＡ-Ｚ]\d+)", r["title"]).group(1))
        place = re.sub(r"\s*Google MAPで確認する|^兵庫県|^養父市", "", f["所在地"]).strip()
        rent = "賃貸" in f["希望区分"] and "売却" not in f["希望区分"]
        price = int(num(f["希望価格"]))
        bad = f.get("修繕必要の有無", "")
        p = base(id=f"hyogo-yabu-{no.lower()}", muni="養父市", place=place, geo="兵庫県養父市" + re.sub(r"（.*?）", "", place), src="hg_yabu", no=no, url=r["url"],
                 office="養父市移住サポートセンター", tel="079-665-5033", deal="売買", price=price, price_text=f"{price:,}万円",
                 built=re.sub(r"(建築|築)$", "", f["築年数"]), year=year_of(f["築年数"]), structure=f["建物構造"], fa=num(f["延床面積"]), la=num(f["宅地面積"]),
                 cond=cond_of(bad), cnote=f"掲載の修繕は「{bad}」", util=f.get("ライフライン", "").replace("・", "").strip(), setting=setting, snote=snote,
                 feats=feats, eye=eye, access=f.get("交通", ""))
        if page == "10071":
            p["cond"], p["ease"], p["cond_note"] = 2, 2, "掲載の修繕欄は「修繕なし」、ポイント欄に「多少の修繕必要」"
        check(p, r["body"])
        ims = [h for _, h in r.get("links", []) if "/wp-content/uploads/" in h and re.search(r"\.(jpe?g|png)$", h, re.I)]
        ims = list(dict.fromkeys(ims))[:14]
        # 先頭の白い図が間取り図（物件ごとに2〜3枚、写真の一覧で確かめた）
        n = YPLAN.get(no.lower(), 0)
        imgs = [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in ims[:n]] + [{"url": u, "caption": ""} for u in ims[n:]]
        out.append((p, {"images": imgs, "credit": "写真：やぶ市空き家バンク（養父市）の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}))
    return out


def asago():
    d = json.loads((RAW / "hg_asago.json").read_text(encoding="utf-8"))
    out = []
    for no, (setting, snote, feats, eye) in ASAGO.items():
        r = next(x for x in d["details"] if no[1:] in Z(x["title"]).replace("－", "-"))
        f = fields(r["body"], AL, "メッセージ")
        place = Z(f["所在地"]).replace("朝来市", "").split("(")[0].strip()
        pr = Z(f["価格（所有者希望）"])
        rent = f["区分"].strip() == "賃貸"
        if rent:
            price, price_text = None, "賃貸 月" + re.search(r"([\d,]+)万円", pr).group(1) + "万円"
        else:
            price = int(num(re.search(r"([\d,]+)万円", pr).group(1)))
            price_text = f"{price:,}万円" + ("（賃貸なら月" + re.search(r"月額\s*([\d,]+)万円", pr).group(1) + "万円）" if "賃貸" in pr else "")
        built = Z(re.search(r"[（(](.+)[)）]", f["建物"]).group(1)) if re.search(r"[（(]", f["建物"]) else f["建物"]
        built = re.sub(r"^((?:明治|大正|昭和)(?:元|\d+)年)建築$", r"\1", built).replace(" ロフトスペースのような中2階あり", "（中2階あり）")
        built = built.replace(" ※登記情報では", "（登記では").replace("明治元年", "明治元年）") if "不詳" in built else built.replace("※", "。")
        bad = f.get("修繕必要の有無", "")
        p = base(id=f"hyogo-asago-{no.lower()}", muni="朝来市", place=place, geo="兵庫県朝来市" + place, src="hg_asago", no=no, url=r["url"],
                 office="朝来市役所 あさご暮らし応援室（空き家バンク担当）", tel="079-672-1492", deal="賃貸" if rent else "売買", price=price, price_text=price_text,
                 built=built, year=year_of(f["建物"]), fa=num(f["延べ床面積"]), la=num(f["敷地面積"]), cond=cond_of(bad), cnote=f"掲載の修繕は「{bad}」",
                 util=f.get("設備", ""), setting=setting, snote=snote, feats=feats, eye=eye, access=f.get("交通", ""), annex=f.get("付帯物件", ""))
        check(p, r["body"])
        # サムネイル名から大きさの指定を外すと元の画像。32桁の名前の画像は間取り図
        full = list(dict.fromkeys(re.sub(r"-\d+x\d+(\.\w+)$", r"\1", u) for u in r["imgs"] if "/wp-content/uploads/" in u))
        plan = [u for u in full if re.search(r"/[0-9a-f]{32}(-\d+)?(-scaled)?\.\w+$|madori[-\w]*\.\w+$|_page-\d+\.jpg$", u)]
        # 名前で見分けられないときは、ページの「間取り図」欄に置かれた最後の画像が間取り図
        plan = plan or full[-1:]
        photos = [u for u in full if u not in plan][:11]
        imgs = [{"url": u, "caption": ""} for u in photos] + [{"url": u, "caption": "間取り図（元の掲載）", "plan": True} for u in plan[:2]]
        out.append((p, {"images": imgs, "credit": "写真：朝来市空き家バンクの物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}))
    return out


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    new = yabu() + asago()
    ids = {p["id"] for p, _ in new}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for p, ph in new:
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("hyogo", len(new))


if __name__ == "__main__":
    main()
