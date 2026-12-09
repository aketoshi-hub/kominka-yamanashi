"""愛知県の古民家（豊田市 空き家情報バンク）を properties.json と photo_sources.json に足す。手で選んだもの。
  python3 scripts/add_aichi.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
PREF = "愛知県"
C = "2026-12-09"
B = "https://www.city.toyota.aichi.jp/_res/projects/default_project/_page_/001/028/"
TEL = {"旭": ("豊田市 旭支所 地域振興担当", "0565-68-2211"), "足助": ("豊田市 足助支所", "0565-62-0601"), "稲武": ("豊田市 稲武支所 地域振興担当", "0565-82-2511"),
       "小原": ("豊田市 小原支所", "0565-65-2001"), "下山": ("豊田市 下山支所", "0565-90-2111"), "松平": ("豊田市 松平支所", "0565-58-0001"),
       "藤岡": ("豊田市 藤岡支所", "0565-76-2102"), "石野": ("豊田市 空き家情報バンク（猿投支所の担当地区）", "0565-62-0610")}


def ty(no, area, town, pdf, **k):
    o, t = TEL[area]
    rom = {"旭": "asahi", "足助": "asuke", "稲武": "inabu", "小原": "obara", "下山": "shimoyama", "松平": "matsudaira", "藤岡": "fujioka", "石野": "sanage"}[area]
    num = re.search(r"\d+", no.translate(str.maketrans("０１２３４５６７８９", "0123456789"))).group(0)
    return dict(id=f"aichi-toyota-{rom}-{num}", muni="豊田市", place=f"{area}地区 {town}", geo_q=f"愛知県豊田市{town}",
                src="toyota", src_no=f"物件登録番号 {no}", pdf=B + pdf, url=B + pdf, office=o, tel=t, **k)


ITEMS = [
 ty("旭－123", "旭", "万根町", "004/asahi123-gai.pdf", deal="売買", price=180, price_text="180万円", built="明治10年（1877年）", year=1877, structure="木造", roof="", floors="", floor_area=252.03, land_area=727.27,
    cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["明治10年、延床252㎡", "倉庫つき、敷地727㎡", "上水道と井戸"], annex="倉庫", setting="village", setting_note="旭地区の万根町、矢作川の支流沿いの山里",
    utilities="上水道・井戸、水洗トイレ、単独浄化槽", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="明治10年、150年近く建っている大きな家が180万円。延床252㎡は、ふつうの家の倍以上ある。資料ははっきり大幅な補修が必要と書き、裏は急傾斜地の特別警戒区域にかかる。家の価値より、どこまで直すかの判断が先に来る物件。傾きと屋根の具合を建築士に見てもらってから考えること。", ease=1, ease_note="大幅な補修と急傾斜地"),
 ty("旭－126", "旭", "須渕町", "004/asahi126-gai.pdf", deal="売買", price=500, price_text="500万円", built="大正8年（1919年）", year=1919, structure="木造", roof="", floors="2階建て", floor_area=285.1, land_area=382.74,
    cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["大正8年、延床285㎡の大きな家", "店舗にも使える条件", "上水道と井戸"], annex="", setting="village", setting_note="旭地区の須渕町",
    utilities="上水道・井戸、汲み取り", hazard="土砂災害警戒区域（土石流・急傾斜地、掲載資料の記載）",
    eye="大正8年の大きな家で、補修は多少で済むと書かれている。持ち主は住まいにも店にも使ってよいとしているので、半分を店や工房にして暮らす使い方ができる。トイレは汲み取りなので、水回りの作り直しは見込んでおくこと。", ease=3, ease_note="多少の補修。トイレは汲み取り"),
 ty("旭－122", "旭", "余平町", "004/asahi122-gai.pdf", deal="売買", price=100, price_text="100万円", built="明治32年（1899年）", year=1899, structure="木造", roof="", floors="", floor_area=86.58, land_area=359.85,
    cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["明治32年の小さな家、86㎡", "倉庫つき", "100万円"], annex="倉庫", setting="village", setting_note="旭地区の中ほど、余平町",
    utilities="上水道、汲み取り", hazard="土砂災害警戒区域（土石流、掲載資料の記載）",
    eye="明治32年、86㎡の小さな家が100万円。傷みは大きいが、小さいので、骨組みを残して全部やり直しても工事の総額が読みやすい。初めての古民家を自分の手で直したい人の練習台にちょうどいい大きさ。", ease=2, ease_note="大幅な補修。小さい"),
 ty("旭－125", "旭", "小畑町", "004/asahi125-gai.pdf", deal="売買・賃貸", price=250, price_text="売却250万円／賃貸 月3万円", built="昭和25年（1950年）", year=1950, structure="木造", roof="", floors="", floor_area=152.52, land_area=381.33,
    cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["買っても借りてもよい", "上水道・水洗トイレ・浄化槽", "居間13畳"], annex="", setting="village", setting_note="旭地区の南東、小畑町",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="土砂災害警戒区域（急傾斜地、掲載資料の記載）",
    eye="昭和25年の家で、上水道に水洗トイレ、浄化槽までそろっている。古民家で水回りが済んでいるのは大きい。月3万円で借りてもよいので、まず住んでみて、気に入れば250万円で買うという順番が取れる。", ease=4, ease_note="水回りが済んでいる"),
 ty("旭－20（再）", "旭", "浅谷町", "004/asahi20sai-gai.pdf", deal="賃貸", price=None, price_text="月1万5千円（賃貸）", built="大正10年（1921年）", year=1921, structure="木造", roof="", floors="", floor_area=103.38, land_area=345.19,
    rooms="和室8畳×4ほか", cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["大正10年、和室8畳が4間", "月1万5千円", "合併浄化槽・水洗トイレ"], annex="", setting="village", setting_note="旭地区の浅谷町",
    utilities="上水道、水洗トイレ、合併浄化槽", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="大正10年の家で、8畳の和室が4つ田の字に並ぶ。襖を外せば32畳の広間になる造り。合併浄化槽で水洗、それで月1万5千円。裏の急傾斜地が特別警戒区域なので、寝る部屋は斜面から遠い側にとること。", ease=4, ease_note="賃貸。水回り済み"),
 ty("足助－99", "足助", "足助町", "005/asuke-99gai.pdf", deal="売買", price=2500, price_text="2,500万円", built="明治10年代", year=None, structure="木造瓦葺", roof="瓦葺き", floors="2階建て", floor_area=342.79, land_area=323.96,
    rooms="主屋：土間、和室17畳ほか、2階に和室4間と台所。別家：和室4間", annex="蔵、別家", cond=2, cond_note="補修が必要（掲載資料の記載）。月1回ほど風を通している",
    features=["足助の重要伝統的建造物群保存地区の伝統的建造物", "主屋・別家・蔵", "支所・小中学校・病院が歩いて行ける"], setting="town", setting_note="足助の古い町並みの中、香嵐渓の近く",
    utilities="上水道、下水道（トイレは屋外）、LPガス", access="バス停まで200m、足助病院まで1.4km", hazard="土砂災害警戒区域（土石流、掲載資料の記載）",
    law="重要伝統的建造物群保存地区内の伝統的建造物。外観にかかわる修繕・増改築には市の許可が要る（修理には補助の制度もある）",
    eye="足助の町並みの中に建つ、明治10年代の商家の造り。国の重要伝統的建造物群保存地区で、この家は伝統的建造物に指定されている。外観は勝手に変えられないが、そのかわり修理には補助が出る。土間と17畳の座敷、別家と蔵まであり、宿や店にするなら町並みそのものが看板になる。駐車場がないのは町なかの宿命。", ease=3, ease_note="保存地区の手続き"),
 ty("足助－120", "足助", "新盛町", "005/asuke120-gai.pdf", deal="売買・賃貸", price=300, price_text="売却300万円／賃貸 月2万円", built="明治30年（1897年）", year=1897, structure="木造", roof="", floors="", floor_area=111.73, land_area=469.65,
    cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["明治30年の家に蔵つき", "車庫と小さな田んぼ（57㎡）", "上水道・水洗トイレ・浄化槽"], annex="蔵、車庫、田", setting="village", setting_note="足助地区の新盛町",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="土砂災害警戒区域（急傾斜地、掲載資料の記載）",
    eye="明治30年の家に、蔵と車庫と小さな田んぼがつく。水洗トイレと浄化槽は入っている。買えば300万円、借りれば月2万円。補修をどちらがやるかは相談と書かれているので、借りる場合も直し方を大家さんと決められる。", ease=4, ease_note="水回り済み、補修は相談"),
 ty("稲武－91", "稲武", "武節町", "006/inabu91-gai.pdf", deal="賃貸", price=None, price_text="月5万円（賃貸、敷金10万円）", built="昭和10年（1935年）", year=1935, structure="木造瓦葺", roof="瓦葺き", floors="2階建て", floor_area=125.53, land_area=289.17,
    rooms="和室8畳・8畳・10畳、縁側、2階に和室5間、かまどのある部屋", annex="蔵、倉庫、家庭菜園", cond=2, cond_note="多少の補修が必要（掲載資料の記載）。令和6年度まで住んでいた",
    features=["かまどのある部屋と中庭、蔵", "稲武の中心で、こども園・小学校・診療所が近い", "下水道"], setting="town", setting_note="稲武の中心、武節町。基幹バスの停留所が目の前",
    utilities="上水道、下水道（トイレは汲み取り式）、LPガス", access="バス停まで40m、診療所まで400m", hazard="資料で確認",
    eye="昭和10年の家で、かまどの部屋と中庭、蔵が残る。去年まで人が住んでいたので、空き家の荒れは少ない。稲武の町の真ん中で、こども園も小学校も歩いて行ける。山の古民家で子育てをしたいなら、まず候補に入る家。", ease=4, ease_note="最近まで居住"),
 ty("稲武－73", "稲武", "川手町", "006/inabu-72gai1224.pdf", deal="売買", price=None, price_text="価格は要相談", built="明治30年（1897年）", year=1897, structure="木造トタン葺き平屋", roof="トタン葺き", floors="平屋（屋根裏あり）", floor_area=166.79, land_area=842.96,
    rooms="和室10畳×3・8畳×2・4畳×2、土間、囲炉裏", annex="土蔵、炭焼き小屋、物置、山林", cond=3, cond_note="補修が必要（掲載資料の記載）。令和5年7月まで居住",
    features=["囲炉裏と土間、炭焼き小屋が残る", "山の水で暮らす（水道は自分で引く）", "土蔵と山林つき"], setting="woods", setting_note="稲武の奥、川手町。支所まで7km",
    utilities="山水、ガスなし、風呂なし、汲み取り", hazard="土砂災害特別警戒区域・警戒区域（掲載資料の記載）",
    law="上水道を引くには本管から約150mの工事を自分で負担する。地権者の同意やポンプが要る場合あり（掲載資料の記載）",
    eye="囲炉裏、土間、炭焼き小屋。明治30年の山の暮らしの道具立てが、ほとんどそのまま残っている家。水は山水で、風呂もガスもない。水道を引くなら150mの工事を自分で持つことになる。それを全部わかった上で、山の暮らしをまるごと引き継ぎたい人のための家。", ease=1, ease_note="水・風呂・ガスから"),
 ty("小原－90", "小原", "簗平町", "007/obara90-gai.pdf", deal="売買", price=100, price_text="100万円", built="昭和30年以前", year=None, structure="木造", roof="", floors="", floor_area=379.16, land_area=664.56,
    cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["延床379㎡の大きな家が100万円", "田んぼつき", "店舗にも使える条件"], annex="田", setting="village", setting_note="小原地区の簗平町、和紙と四季桜の里",
    utilities="上水道（井戸は使えない）、水洗トイレ", hazard="土砂災害警戒区域（急傾斜地、掲載資料の記載）",
    eye="延床379㎡、建物だけで100坪を超える家が100万円。全部を直す必要はない。住む部分だけ先に直して、残りは物置か、あとで工房や宿にする。大きな古民家は、こういう段階の踏み方で手に入れるもの。", ease=2, ease_note="大幅な補修。大きい"),
 ty("小原－72", "小原", "大平町", "007/obara72-gaiyou2.pdf", deal="売買", price=100, price_text="100万円", built="昭和30年以前", year=None, structure="木造", roof="", floors="", floor_area=95.7, land_area=598.19,
    cond=2, cond_note="補修が必要（掲載資料の記載）", features=["小さめの家と納屋", "宅地と山林で598㎡", "上水道・水洗トイレ・浄化槽"], annex="納屋、山林", setting="village", setting_note="小原地区の大平町",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="土砂災害警戒区域（急傾斜地、掲載資料の記載）",
    eye="96㎡の手ごろな家に納屋と山林がついて100万円。水洗と浄化槽は済んでいる。納屋は薪置き場にも作業場にもなる。小さく始めて、山の手入れを覚えていく暮らしに向く。", ease=3, ease_note="水回り済み"),
 ty("小原－74（再）", "小原", "大平町", "007/obara74-gaicolor.pdf", deal="賃貸", price=None, price_text="月5万円（賃貸、敷金なし）", built="昭和30年以前", year=None, structure="木造", roof="", floors="", floor_area=251.01, land_area=479.0,
    cond=2, cond_note="多少の補修が必要。補修は持ち主が行う（掲載資料の記載）", features=["補修は大家さんが持つ", "納屋つき、延床251㎡", "店舗にも使える条件"], annex="納屋", setting="village", setting_note="小原地区の大平町",
    utilities="上水道（屋外）・井戸（屋内）、水洗トイレ", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="賃貸で、補修は持ち主がやると書いてある。古民家の賃貸でこれは珍しい。251㎡と広く、店にも使ってよい。家賃5万円で、直す費用を持たずに大きな古民家を試せる。", ease=4, ease_note="補修は大家さん"),
 ty("小原－14", "小原", "前洞町", "007/obara-14-butsu.pdf", deal="賃貸", price=None, price_text="月7万円（賃貸）", built="昭和30年以前（一部 昭和53年）", year=None, structure="木造平屋 トタン葺き・瓦葺き", roof="トタン・瓦葺き", floors="平屋", floor_area=161, land_area=696,
    rooms="和室8畳×4、洋室10畳・6畳", annex="車庫", cond=3, cond_note="大幅な修繕が必要。費用の負担は相談（掲載資料の記載）", features=["8畳の和室が4間の平屋", "宅地696㎡、駐車3台", "簡易水道と井戸"], setting="village", setting_note="小原地区の前洞町",
    utilities="簡易水道・井戸、水洗トイレ（浄化槽）、LPガス", hazard="急傾斜地崩壊危険箇所（掲載資料の記載）",
    eye="8畳の和室が4つの平屋。月7万円は山の賃貸としては高めで、しかも大幅な修繕が要る。修繕の費用をどう分けるかを相談できるので、直す分を家賃で差し引いてもらう交渉が鍵になる。", ease=2, ease_note="修繕の分担しだい"),
 ty("下山－65", "下山", "平瀬町", "008/simoyama65-gai.pdf", deal="賃貸", price=None, price_text="月2万5千円（賃貸）", built="明治24年（1891年）", year=1891, structure="木造", roof="", floors="", floor_area=115.04, land_area=565.28,
    rooms="居間12畳ほか", cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["明治24年、居間12畳", "土砂災害の区域にかからない", "上水道・水洗トイレ・浄化槽"], annex="", setting="village", setting_note="下山地区の平瀬町。豊田の市街や岡崎まで車で30分ほど",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="土砂災害警戒区域・特別警戒区域ともに該当なし（掲載資料の記載）",
    eye="明治24年の家で、土砂災害の区域にかからない。山あいの古民家ではこれだけで値打ちがある。水回りは済んでいて月2万5千円。下山は豊田や岡崎へ車で30分ほどなので、町に勤めながら明治の家に住める。", ease=4, ease_note="区域外、水回り済み"),
 ty("下山－50", "下山", "大沼町", "008/simoyama50gaihennkou.pdf", deal="売買", price=60, price_text="60万円", built="昭和2年（1927年）ほか", year=1927, structure="木造", roof="", floors="", floor_area=206.57, land_area=104.91,
    cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["60万円", "店舗にも使える条件", "上水道・水洗トイレ・浄化槽"], annex="道路向かいの付帯物件", setting="village", setting_note="下山地区の大沼町",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="資料で確認",
    eye="昭和2年の家ほかがまとめて60万円。敷地は105㎡と狭いが、建物は206㎡ある。道を挟んだ向かいにも付帯の建物がある。大幅な補修が要るので、全部を残すより、いいところだけを残して減築する考え方が合う。", ease=1, ease_note="大幅な補修"),
 ty("猿投－12", "石野", "石野町", "009/sanage12-gai.pdf", deal="売買", price=1100, price_text="1,100万円", built="大正14年（1925年）", year=1925, structure="木造", roof="", floors="", floor_area=135.53, land_area=714.03,
    rooms="居間9.1畳、和室6畳ほか", cond=2, cond_note="多少の補修が必要（掲載資料の記載）", features=["大正14年、敷地714㎡", "豊田の市街に近い石野地区", "店舗にも使える条件"], annex="", setting="village", setting_note="猿投山のふもと、石野地区。三河線の廃線跡が残る谷あい",
    utilities="上水道、汲み取り", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="大正14年の家で、敷地が714㎡ある。石野は豊田の市街から近い山里で、山村地域の中では通勤しやすい。1,100万円は周りより高いが、そのぶん立地を買う家。汲み取りなので水回りの費用は別に見ておくこと。", ease=3, ease_note="多少の補修。汲み取り"),
 ty("松平－21", "松平", "長沢町", "010/matsu-21gai2.pdf", deal="売買", price=95, price_text="95万円", built="昭和22年（1947年）", year=1947, structure="木造", roof="", floors="2階建て", floor_area=287.87, land_area=504.71,
    rooms="1階 和室6畳×2ほか", annex="工場ほか", cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["延床288㎡、工場つき", "95万円", "井戸水"], setting="village", setting_note="松平地区の長沢町、巴川の支流沿い",
    utilities="井戸、汲み取り", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="昭和22年の家に、工場がついて95万円。工場はそのまま工房や作業場になる。ものづくりをする人にとっては、家より工場のほうが値打ちがあるかもしれない。水は井戸、トイレは汲み取りで、傷みも大きい。", ease=1, ease_note="大幅な補修、井戸と汲み取り"),
 ty("藤岡－5", "藤岡", "下川口町", "012/hujioka5-syuuseigai.pdf", deal="売買", price=500, price_text="500万円", built="昭和3年（1928年）", year=1928, structure="木造", roof="", floors="", floor_area=111.56, land_area=140.49,
    rooms="居間8畳ほか", annex="倉庫", cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["昭和3年、居間8畳", "倉庫つき", "上水道・水洗トイレ・浄化槽"], setting="village", setting_note="藤岡地区の御作（みつくり）、下川口町。矢作川とふじの回廊の近く",
    utilities="上水道、水洗トイレ、単独浄化槽", hazard="土砂災害特別警戒区域・警戒区域（急傾斜地、掲載資料の記載）",
    eye="昭和3年の家。水洗と浄化槽は入っているが、資料は大幅な補修が必要と書く。藤岡は豊田の市街から近い側の山里で、春はふじの回廊の藤で知られる。500万円に補修費を足した総額で、ほかの家と比べてみること。", ease=2, ease_note="大幅な補修"),
]
CREDIT = {"toyota": "写真：豊田市 空き家情報バンクの物件資料"}


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("aichi-")}
    for it in ITEMS:
        p = {"beams": "", "land_note": "", "access": "", "rooms": "", "law": "", "pref": PREF, "checked": C, **it}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        phs["props"][p["id"]] = {"pdf": p["pdf"], "credit": CREDIT[p["src"]], "credit_url": p["pdf"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("aichi", len(ITEMS))


if __name__ == "__main__":
    main()
