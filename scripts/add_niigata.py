"""新潟県の古民家を足す（第5弾）。県の「にいがた暮らし 空き家情報検索」（県と市町村の空き家バンクをまとめた県のサイト）と、
阿賀町・小千谷市・見附市の空き家バンクから、戦前（昭和25年まで）の家だけを選んだ。
阿賀町4件（町のバンク）、糸魚川市6件（市の空き家バンク掲載物件。県のサイトで読む、仲介は宅建業者）、小千谷市3件（市の物件カードPDF）、
胎内市2件（県のサイト）、見附市1件（市の中古住宅紹介サイト）。
阿賀町の津-空き家73は「交渉中」、小千谷市No.128は市の登録中一覧にないので外した。
値は data/raw/banks/ng_*.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
  python3 scripts/add_niigata.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "新潟県"
C = "2026-12-19"
Z = lambda s: unicodedata.normalize("NFKC", s)
NK = "https://niigatakurashi.com/akiya/"
AG = "https://www.town.aga.niigata.jp/material/recruit/2/"

AGA = dict(muni="阿賀町", src="ng_aga", office="阿賀町 まちづくり観光課（空き家バンク）", tel="0254-92-4766")
ITO = dict(muni="糸魚川市", src="ng_kurashi")
OJI = dict(muni="小千谷市", src="ng_ojiya", office="小千谷市 商工振興課 U・Iターン支援室", tel="0258-83-3556")
TAI = dict(muni="胎内市", src="ng_kurashi", office="胎内市 市民生活課 生活環境係（空き家バンク）", tel="0254-43-6111")
MIT = dict(muni="見附市", src="ng_mitsuke", office="見附市 都市環境課（空き家バンク）", tel="0258-62-1700")


def nk_imgs(nid, plan_i=None, skip=()):
    """県のサイトの物件ページの画像（重複と「画像なし」を除く）。plan_i は間取り図の番号"""
    d = json.loads((RAW / "ng_kurashi.json").read_text(encoding="utf-8"))
    r = next(x for x in d["details"] if x["url"].rstrip("/").endswith("/" + nid))
    urls = []
    for u in r["imgs"]:
        if u not in urls and "noimg" not in u:
            urls.append(u)
    out = []
    for i, u in enumerate(urls):
        if i in skip:
            continue
        im = {"url": u, "caption": ""}
        if i == plan_i or (plan_i == -1 and i == len(urls) - 1):
            im.update(caption="間取り図（元の掲載）", plan=True)
        out.append(im)
    return out


def aga_imgs(no, names):
    return [{"url": AG + f"{no}/" + n, "caption": ""} for n in names]


P = [
 # 阿賀町（町の空き家バンク）
 dict(AGA, key="/detail/178?ck=1", no="鹿-空き家27", id="niigata-aga-shika27", place="水沢区", geo="新潟県阿賀町日出谷", lnote="赤い円は大字日出谷の中心で、物件の場所そのものではありません（水沢区は日出谷の中の集落）。距離はそこからの直線距離です。", deal="売買", price=50, price_text="50万円（交渉可能）",
      built="1885年（明治18年）", year=1885, fa=183.04, la=446.93, cond=2, cnote="給湯機とお風呂は要修繕（町の掲載による）", structure="木造平屋建",
      util="水道、電気（契約中）、風呂、汲み取りトイレ", annex="駐車2台、家庭菜園ができる敷地", rooms="6K",
      access="磐越西線 日出谷駅まで約2.9km、温泉まで車で10分", land_note="",
      must=["183.04", "446.93", "500000円", "明治18年", "鹿-空き家27"], setting="village", snote="鹿瀬地区の水沢。阿賀野川の山あい",
      feats=["明治18年の平屋の古民家", "6Kで階段のない暮らし", "50万円（交渉可能）"],
      eye="1885年の平屋で、町も「昔ながらの雰囲気が残る古民家」と書いている。6Kに広い座敷、赤い屋根の外観。すぐに住める状態とされているが、給湯機と風呂は直す必要がある。トイレは汲み取り。50万円なので、浮いたお金を水回りと断熱に回せる。冬の雪下ろしの段取りは集落の人に聞いておくこと。",
      imgs=aga_imgs(178, ["20260202160549618.jpeg", "20260202160857150.jpeg", "20260202161016048.jpeg", "20260202160916695.jpeg", "20260202161028213.jpeg"]),
      plan_pages=[AG + "178/20260202160537762.pdf"]),
 dict(AGA, key="/detail/165?ck=1", no="津-空き家63", id="niigata-aga-tsu63", place="津川6区", deal="売買", price=50, price_text="50万円（交渉可能）",
      built="1937年（昭和12年）", year=1937, fa=150.4, la=412.24, cond=2, cnote="町の掲載に補修の記載はなく、県のサイトでは補修「要」", structure="木造2階建",
      util="水道、電気（休止中）、風呂、汲み取りトイレ", annex="納屋。駐車スペースなし", rooms="5DK",
      access="磐越西線 津川駅まで徒歩20分、磐越自動車道 津川ICまで車で5分", land_note="駐車スペースがない（町の掲載による）",
      must=["150.4", "412.24", "500000円", "昭和12年", "津-空き家63"], setting="town", snote="津川の町なか。スーパーまで徒歩10分",
      feats=["昭和12年の木造2階建て", "津川の町なか、納屋つき", "50万円（交渉可能）"],
      eye="1937年の2階建てが津川の中心近くにある。スーパーまで歩いて10分、県立病院まで800m。2階に8帖の和室が2つと長い廊下、川側に縁側。車を置く場所がないので、近くで駐車場を借りられるかを先に確かめること。トイレは汲み取り。",
      imgs=aga_imgs(165, ["20250619182545171.jpeg", "20250619182549828.jpeg", "20250619182555198.jpeg", "20250619182600597.jpeg"]),
      plan_pages=[AG + "165/20260120172145779.pdf"]),
 dict(AGA, key="/detail/198?ck=1", no="三－空き家46", id="niigata-aga-mi46", place="綱木区", deal="売買", price=150, price_text="150万円",
      built="1926年（昭和元年）", year=1926, fa=265.15, la=746.93, cond=2, cnote="水回りの給排水配管の接続工事が必要（町の掲載による）", structure="木造2階建て",
      util="水道、電気（契約中）、風呂、水洗トイレ", annex="蔵、車庫、駐車2台。自然農ができる田んぼ（小作）1.4町歩", rooms="7K",
      access="磐越西線 津川駅まで約21km、津川ICまで約23km", land_note="",
      must=["265.15", "746.93", "1500000円", "昭和元年", "三－空き家46"], setting="village", snote="三川地区の綱木。スーパーまで約20kmの山里",
      feats=["昭和元年の7K、蔵と車庫つき", "田んぼ1.4町歩を小作できる", "150万円"],
      eye="昭和元年の2階建てに蔵と車庫がつき、自然農ができる田んぼ1.4町歩（小作）が一緒に出ている。スーパーもコンビニも20km先で、町なかの暮らしとは別物。米を作りながら住む人のための家。給排水の配管をつなぐ工事が要るので、見積もりを取ってから決めること。",
      imgs=aga_imgs(198, ["20261130110527445.JPG", "20261130110539202.JPG", "20261130110557807.JPG", "20261130110614733.JPG"]),
      plan_pages=[AG + "198/20261130105754933.pdf"]),
 dict(AGA, key="/detail/194?ck=1", no="上－空き家29", id="niigata-aga-kami29", place="原区", geo="新潟県阿賀町日野川", lnote="赤い円は大字日野川の中心で、物件の場所そのものではありません（原区は日野川の中の集落）。距離はそこからの直線距離です。", deal="売買", price=5, price_text="5万円（交渉可能）",
      built="1944年（昭和19年）。1階の一部は昭和50年、2階は昭和56年", year=1944, fa=173.68, la=214, cond=2, cnote="お風呂のボイラーと燃料タンクの修繕が必要（町の掲載による）", structure="木造2階建て",
      util="水道、電気（契約中）、風呂、水洗トイレ", annex="駐車1台", rooms="7K",
      access="磐越西線 津川駅まで約11km、津川ICまで約10km", land_note="家の前の道は除雪路線（町の掲載による）",
      must=["173.68", "214", "50000円", "昭和19年", "昭和56年", "上－空き家29"], setting="village", snote="上川地区の原。温泉が5km圏内",
      feats=["昭和19年の1階に増築を重ねた7K", "家の前が除雪路線", "5万円（交渉可能）"],
      eye="1階の古い部分が1944年で、昭和50年と56年に増築している。古民家の部分と後の部分が混ざった家なので、どこを残してどこを直すかを分けて考える。家の前は除雪路線で、冬の出入りの心配は少ない。5万円。風呂のボイラーと燃料タンクは直す必要がある。",
      imgs=aga_imgs(194, ["20261014113820664.jpeg", "20261014114003460.jpeg", "20261014114016459.jpeg", "20261014114030227.jpeg", "20261014114045323.jpeg"]),
      plan_pages=[AG + "194/20261014113437301.PDF"]),
 # 糸魚川市（市の空き家バンク掲載物件。県のサイトで読む）
 dict(ITO, key="/75503/", no="青-63", id="niigata-itoigawa-o63", place="青海大沢", deal="売買", price=200, price_text="200万円",
      office="有限会社 田村家具店（糸魚川市空き家バンクの仲介）", tel="025-523-2438",
      built="1920年（大正9年）", year=1920, fa=197.37, la=None, cond=2, cnote="掲載の補修は「多少の補修が必要」", structure="木造2階建て",
      util="（掲載に記載なし）", annex="残置物あり。いまは民泊施設として営業中", rooms="5K以上",
      access="えちごトキめき鉄道 青海駅から2300m", land_note="いまは民泊施設として営業中（県のサイトの掲載による）",
      must=["197.37", "200万円", "1920年04月", "青海大沢"], setting="village", snote="青海の大沢。海と山にはさまれた集落",
      feats=["大正9年の吹き抜けのある家", "民泊として営業中", "200万円"],
      eye="1920年の家で、吹き抜けが見どころになっている。いまは民泊として営業していて、掲載もインバウンドや民泊の事業向けに出している。外から見ると改装されているが、中は太い梁と畳の続き間が残る。住むなら、民泊の設備をどこまで残すかを仲介業者と相談すること。",
      imgs=nk_imgs("75503", plan_i=-1)),
 dict(ITO, key="/85543/", no="能-100", id="niigata-itoigawa-n100", place="能生", deal="売買", price=495, price_text="495万円",
      office="いえ・土地不動産Labo（糸魚川市空き家バンクの仲介）", tel="025-562-1426",
      built="1906年（明治39年）", year=1906, fa=237.91, la=None, cond=3, cnote="掲載の補修は「大規模な補修が必要」。令和7年4月に内装の一部とルーフバルコニーの防水をリフォーム済み", structure="木造2階建",
      util="（掲載に記載なし）", annex="ルーフバルコニー、残置物少量", rooms="5K以上",
      access="えちごトキめき鉄道 能生駅から800m、スーパーまで約220m", land_note="",
      must=["237.91", "495万円", "1906年07月", "能生"], setting="town", snote="能生の街なか。スーパーまで約220m",
      feats=["明治39年の町家造り", "掘りごたつと欄間の座敷", "495万円"],
      eye="1906年の町家で、間口が狭く奥に長い。座敷には掘りごたつと透かし彫りの欄間が残る。駅まで800m、スーパーまで220mと、古い家にしては暮らしやすい場所にある。令和7年に内装の一部と屋上の防水は直してあるが、全体としては大規模な補修が要ると書かれている。",
      imgs=nk_imgs("85543", plan_i=-1)),
 dict(ITO, key="/85705/", no="糸-156", id="niigata-itoigawa-i156", place="岩木", deal="売買", price=180, price_text="180万円",
      office="リアルエステイト Zest（糸魚川市空き家バンクの仲介）", tel="025-543-8358",
      built="1868年（明治元年）", year=1868, fa=215.69, la=None, cond=3, cnote="掲載の補修は「大規模な補修」", structure="木造平屋",
      util="（掲載に記載なし）", annex="残置物なし", rooms="5K以上",
      access="えちごトキめき鉄道 糸魚川駅から4000m", land_note="",
      must=["215.69", "180万円", "1868年01月", "岩木"], setting="village", snote="岩木。ヒスイの湯まで約2.2km",
      feats=["1868年の平屋の古民家", "広い土間と太い梁", "180万円、残置物なし"],
      eye="1868年の平屋で、広い土間と黒い梁がそのまま残る。平成26年から空いていて、大規模な補修が要る。残置物がないので、片付けから始めなくていい。土間を生かして店や工房にする使い方も掲載に書かれている。海でヒスイを拾える場所まで近い。",
      imgs=nk_imgs("85705", plan_i=-1)),
 dict(ITO, key="/85951/", no="糸-266", id="niigata-itoigawa-i266", place="新鉄", deal="売買", price=150, price_text="150万円",
      office="ハウスドゥ上越市役所前 カネヨ物産株式会社（糸魚川市空き家バンクの仲介）", tel="025-522-5553",
      built="1929年（昭和4年）", year=1929, fa=115.69, la=None, cond=2, cnote="掲載の補修は「多少の補修」", structure="木造2階建て",
      util="（掲載に記載なし）", annex="裏に広い庭、倉庫と物置", rooms="5K以上",
      access="えちごトキめき鉄道 糸魚川駅から1000m、コンビニまで約350m", land_note="",
      must=["115.69", "150万円", "1929年07月", "新鉄"], setting="town", snote="糸魚川の街なか、新鉄。駅まで1km",
      feats=["昭和4年の雁木造りの町家", "裏に家庭菜園ができる庭", "150万円"],
      eye="1929年の町家で、表に雁木が残る。雪国の通りに屋根をかけた雁木は、もう街なかでも数が減った。駅まで1km、コンビニまで350m。裏に広い庭があって野菜を作れる。補修は多少と書かれていて、手を入れれば早く住める部類に入る。",
      imgs=nk_imgs("85951", plan_i=-1)),
 dict(ITO, key="/108822/", no="能-116", id="niigata-itoigawa-n116", place="下倉", deal="売買", price=120, price_text="120万円",
      office="いえ・土地不動産Labo（糸魚川市空き家バンクの仲介）", tel="025-562-1426",
      built="1906年（明治39年）", year=1906, fa=190.16, la=None, cond=2, cnote="掲載の補修は「多少の補修が必要」", structure="木造2階建",
      util="（掲載に記載なし）", annex="残置物あり", rooms="5K以上",
      access="えちごトキめき鉄道 能生駅から約6,600m、柵口温泉まで約6,500m", land_note="",
      must=["190.16", "120万円", "1906年01月", "下倉"], setting="mountain", snote="下倉。集落の一番奥、シャルマン火打スキー場まで約12km",
      feats=["明治39年、吹き抜けの広間", "集落の一番奥の一軒家", "120万円"],
      eye="1906年の家で、広間は天井を抜いて梁を見せてある。前の住人が手を入れて住んでいた跡があり、補修は多少で済むと書かれている。集落の一番奥にあって、まわりは山だけ。スキー場まで12km、温泉まで6.5km。冬の道がどこまで除雪されるかは、見学のときに必ず聞くこと。",
      imgs=nk_imgs("108822", plan_i=-1)),
 dict(ITO, key="/109113/", no="能-113", id="niigata-itoigawa-n113", place="島道", deal="売買", price=130, price_text="130万円",
      office="いえ・土地不動産Labo（糸魚川市空き家バンクの仲介）", tel="025-562-1426",
      built="1945年（昭和20年）", year=1945, fa=176.02, la=None, cond=2, cnote="掲載の補修は「多少の補修が必要」", structure="木造2階建て",
      util="（掲載に記載なし）", annex="屋根裏収納、残置物あり", rooms="5K以上",
      access="えちごトキめき鉄道 能生駅から約5,700m", land_note="",
      must=["176.02", "130万円", "1945年01月", "島道"], setting="mountain", snote="島道。能生川沿いの山あい",
      feats=["昭和20年の木造2階建て", "15帖の座敷と屋根裏収納", "130万円"],
      eye="1945年の2階建てで、1階に15帖の座敷と10帖の部屋が並ぶ。玄関の土間は広く、梁は黒く太い。平成28年ごろから空いている。外壁の板は傷んでいるが、補修は多少と書かれている。農作業をしたい人向けと掲載にある。",
      imgs=nk_imgs("109113", plan_i=-1)),
 # 小千谷市（市の物件カードPDF。写真は県のサイトの同じ物件ページから）
 dict(OJI, key="44136.pdf", no="No.238", id="niigata-ojiya-238", place="大字小栗山", nk="124424", deal="売買", price=500, price_text="500万円",
      built="1916年（大正5年）", year=1916, fa=166.48, la=380.78, cond=2, cnote="給湯器の修繕が必要（市の物件カードによる）", structure="木造2階建て、亜鉛メッキ鋼板葺",
      util="プロパンガス、水道、汲み取り式（簡易水洗）、風呂", annex="インナーガレージ（14.68㎡）、敷地内に鯉の越冬施設、農地", rooms="5K",
      access="JR小千谷駅から4.7km、関越道 小千谷ICから7.6km", land_note="土砂災害警戒区域。都市計画区域外（市の物件カードによる）",
      must=["166.48", "380.78", "500万円", "大正5年", "物件No.238"], setting="village", snote="小栗山（朝日）。錦鯉の里の山あい",
      feats=["大正5年の家、外観は改装済み", "鯉の越冬施設と農地つき", "500万円"],
      eye="1916年の家だが、外観は改装されていて古さは見えない。中は和室8帖が2つと洋室10帖。敷地に鯉の越冬施設がある。錦鯉の産地らしい物件で、農地もつく。土砂災害警戒区域に入っているので、裏山の様子を見学で確かめること。",
      imgs_from="124424", plan_i=1, card=True),
 dict(OJI, key="39590.pdf", no="No.172", id="niigata-ojiya-172", place="片貝町", nk="122682", deal="売買", price=400, price_text="400万円",
      built="1914年（大正3年）", year=1914, fa=165.55, la=776.48, cond=1, cnote="市の物件カードの工事の必要性は「特になし」", structure="木造2階建て、亜鉛メッキ鋼板葺",
      util="都市ガス、水道、下水道、水洗トイレ、風呂", annex="別棟の物置、駐車スペース", rooms="8DK",
      access="JR来迎寺駅から3.3km、関越道 長岡南越路ICから3.5km", land_note="第一種住居地域（市の物件カードによる）",
      must=["165.55", "776.48", "400万円", "大正", "物件No.172"], setting="town", snote="片貝町（新屋敷）。花火の町",
      feats=["大正3年の8DK", "都市ガス・下水道つき", "400万円"],
      eye="1914年の家で、片貝の新屋敷にある。都市ガスと下水道が来ていて、工事の必要は「特になし」と市の物件カードにある。古い家でこれは珍しい。8DKで、2階に納戸。敷地は776㎡と広く、別棟の物置もつく。四尺玉の花火で知られる町で、秋の祭りは町じゅうで支える。",
      imgs_from="122682", plan_i=1, card=True),
 dict(OJI, key="38243.pdf", no="No.154", id="niigata-ojiya-154", place="片貝町", nk="122691", deal="売買", price=400, price_text="400万円",
      built="1933年（昭和8年）", year=1933, fa=249.57, la=537.37, cond=2, cnote="市の物件カードに工事の記載なし。下水道は未接続", structure="木造2階建て、亜鉛メッキ鋼板葺",
      util="都市ガス、水道、下水道（未接続）、浄化槽、風呂", annex="物置、畑", rooms="18DK",
      access="JR来迎寺駅から2.9km、関越道 長岡南越路ICから3.0km", land_note="第一種住居地域。前面道路に段差あり（市の物件カードによる）。元の掲載に間取り図はない",
      must=["249.57", "537.37", "400万円", "昭和8年", "物件No.154"], setting="town", snote="片貝町（五之町）",
      feats=["昭和8年の18DKの大きな家", "物置と畑つき", "400万円"],
      eye="1933年の2階建てで、部屋が18もある。延床は250㎡近い。宿や人が集まる場所に使える大きさがある。下水道が来ているがつながっておらず、いまは浄化槽。前の道に段差がある。元の掲載に間取り図がないので、見学のときに部屋の並びを写してくること。",
      imgs_from="122691", plan_i=None, card=True),
 # 胎内市（県のサイト）
 dict(TAI, key="/124313/", no="2023-001", id="niigata-tainai-2023-001", place="荒井浜", deal="売買", price=100, price_text="100万円",
      built="1919年（大正8年）", year=1919, fa=139.1, la=None, cond=2, cnote="掲載の補修は「要」", structure="木造",
      util="（掲載に記載なし）", annex="残置物あり", rooms="7DK",
      access="JR羽越本線 平木田駅から車で6.0km", land_note="",
      must=["139.1", "100万円", "1919年", "2023-001"], setting="village", snote="荒井浜。海の近く",
      feats=["大正8年の7DK", "海の近くの平屋", "100万円"],
      eye="1919年の家が海の近くにある。外観は改装されて新しく見えるが、中は昔ながらの続き間の7DK。市も「昔ながらの趣」と書いている。補修は要る。100万円。浜風と塩で外まわりが傷みやすいので、屋根と外壁の状態を見ておくこと。",
      imgs=nk_imgs("124313", plan_i=2)),
 dict(TAI, key="/124140/", no="2026-003", id="niigata-tainai-2026-003", place="大出", deal="売買", price=50, price_text="50万円",
      built="1935年（昭和10年）", year=1935, fa=110.96, la=None, cond=2, cnote="掲載の補修は「要」", structure="木造",
      util="（掲載に記載なし）", annex="庭10坪以上、残置物あり", rooms="5K以上",
      access="JR羽越本線 平木田駅から車で3.7km", land_note="",
      must=["110.96", "50万円", "1935年", "2026-003"], setting="village", snote="大出の集落",
      feats=["昭和10年の木造2階建て", "全居室6畳以上、庭つき", "50万円"],
      eye="1935年の2階建てで、部屋は全部6畳以上ある。中はフローリングに張り替えた部屋もあり、台所や洗面も新しい。2023年から空いている。庭は10坪以上で、家庭菜園ができる。50万円。",
      imgs=nk_imgs("124140", plan_i=2)),
 # 見附市（市の中古住宅紹介サイト「豊かな住まい」）
 dict(MIT, key="/house/s70/", no="S-70", id="niigata-mitsuke-s70", place="名木野町", deal="売買", price=260, price_text="260万円",
      office="有限会社久保田工業（見附市空き家バンクの仲介）", tel="0258-62-7121",
      built="1947年（昭和22年）", year=1947, fa=128.97, fa_parts=True, la=622.55, cond=2, cnote="掲載の補修は「多少の補修必要」（入居者負担）", structure="木造2階建て",
      util="電気、都市ガス、上水道、浄化槽、水洗トイレ（和式）、ガス風呂", annex="庭。車庫・物置なし", rooms="1階 和室6帖×3・洋室2、2階 和室6帖×2",
      access="見附駅まで5.4km、バス停まで0.1km", land_note="敷地の入り口付近に赤道（里道）がある（市の掲載による）。延床は1階99.16㎡と2階29.81㎡の合計",
      must=["99.16", "29.81", "622.55", "260万円", "昭和22年", "S-70"], setting="village", snote="名木野。田んぼに囲まれた地域、保育園まで0.85km",
      feats=["昭和22年の木造2階建て", "保育園・小中学校が1km以内", "260万円"],
      eye="1947年の家で、まわりは田んぼが広がる。秋には一面が稲穂の色になる。保育園まで850m、小学校まで900m、中学校まで500mと、子どもを育てる家としての条件がいい。定期的に管理されていて、補修は多少と書かれている。トイレが和式なので、ここは最初に直すところになる。",
      imgs=[{"url": "https://sumai-mitsuke.com/wp-content/uploads/2021/11/" + n, "caption": ""} for n in ["S70.jpg", "IMG_9283.jpg", "IMG_9285.jpg", "IMG_9287.jpg", "IMG_9289.jpg", "IMG_9296.jpg", "IMG_9291.jpg"]],
      plan_pages=["https://sumai-mitsuke.com/wp-content/uploads/2021/11/7d7d24398055681d8492f8e718417e47.pdf"]),
]


def raw(src, key):
    d = json.loads((RAW / f"{src}.json").read_text(encoding="utf-8"))
    for r in d["details"]:
        if r["url"].endswith(key):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    for k in ("fa", "la"):
        if q.get(k) and not (k == "fa" and q.get("fa_parts")):
            assert f'{q[k]:.2f}'.rstrip("0").rstrip(".") in bz, (q["id"], k)


SRC = {"ng_aga": "ng_aga2", "ng_kurashi": "ng_kurashi", "ng_ojiya": "ng_ojiya", "ng_mitsuke": "ng_mitsuke2"}
CREDIT = {"ng_aga": "阿賀町空き家バンク", "ng_kurashi": "にいがた暮らし 空き家情報検索（新潟県）", "ng_ojiya": "にいがた暮らし 空き家情報検索（新潟県）",
          "ng_mitsuke": "見附市公式中古住宅紹介サイト 豊かな住まい"}


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = raw(SRC[q["src"]], q["key"])
        check(q, r["body"])
        if q["src"] == "ng_ojiya":
            # 写真の載っている県のサイトの同じ物件ページでも番号と面積を照らす
            check(dict(q, must=[str(q["fa"]), str(q["year"])], la=None), raw("ng_kurashi", "/" + q["nk"] + "/")["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        p = {"id": q["id"], "pref": PREF, "muni": q["muni"], "place": q["place"], "geo_q": q.get("geo") or PREF + q["muni"] + place, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q.get("structure", "木造"), "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q.get("rooms", ""),
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "土砂災害の区域に入っている（元の掲載による）" if "土砂災害" in q["land_note"] else "資料に記載なし。地図で確認",
             "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q["src"] == "ng_ojiya":
            p["list_url"] = "https://www.city.ojiya.niigata.jp/site/iju/akiyabank-bukken.html"  # 築年は一覧表のほうに「大正3年築」と書かれている
        if q.get("lnote"):
            p["loc_note"] = q["lnote"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if q.get("imgs_from"):
            imgs = nk_imgs(q["imgs_from"], plan_i=q["plan_i"])
            ph = {"images": imgs, "credit": "写真：" + CREDIT[q["src"]] + "の物件ページ", "credit_url": NK + q["imgs_from"] + "/", "geo_q": p["geo_q"]}
        else:
            ph = {"images": q["imgs"], "credit": "写真：" + CREDIT[q["src"]] + "の物件ページ", "credit_url": p["url"], "geo_q": p["geo_q"]}
        if q.get("plan_pages"):
            ph["plan_pages"] = q["plan_pages"]
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("niigata", len(P))


if __name__ == "__main__":
    main()
