"""福井県と滋賀県の古民家を足す（12/21 の毎日2県）。
福井：県の「ふくい空き家情報バンク」（県内17市町の登録物件をまとめた県のサイト、古民家ナビ）から、戦前の家と古民家ナビの家。
滋賀：米原市空家・空地バンク（市の空き家バンクを NPO法人 滋賀・まいばら空き家対策会 が運営、恋する空き家プロジェクト）と、
日野町空き家・空き地情報登録制度（町の建設計画課）。
値は data/raw/banks/*.json の本文から手で写し、check() で数字が本文に入っているかを確かめる。
  python3 scripts/add_fukui_shiga.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
C = "2026-12-21"
Z = lambda s: unicodedata.normalize("NFKC", s)
FK = "福井県"
SG = "滋賀県"
KM = "https://koisuru-akiya.com/wp-content/uploads/"
HN = "https://www.town.shiga-hino.lg.jp/cmsfiles/contents/0000002/2170/"

# 福井：物件写真（item/{番号}/now/）の何番目が間取りか（preview_imgs で確かめた）。None は写真に間取りがなく、登録カードPDFを間取りとして描く
# 県バンクの /now/ 画像のうち間取り図の番号（0から）と、登録カードPDFで間取りのあるページ（0から）
FK_PLAN = {24: [19, 20], 87: [2, 3], 88: [8], 92: [19, 20]}
FK_CARD = {7: [1], 23: [2], 25: [1], 76: [2], 77: [2], 79: [2]}


def fk(n, **k):
    k.update(pref=FK, src="fk_pref", key=f"/estate/detail/{n}", fkno=n)
    return k


MB = dict(pref=SG, muni="米原市", src="sg_maibara", office="NPO法人 滋賀・まいばら空き家対策会（米原市空家・空地バンク）", tel="0749-56-1034")
HINO = dict(pref=SG, muni="日野町", src="sg_hino", office="日野町 建設計画課 都市計画担当", tel="0748-52-6567")


def mb(folder, first, plan, rest):
    return ([{"url": KM + folder + first, "caption": ""}] + [{"url": KM + folder + n, "caption": ""} for n in rest]
            + [{"url": KM + folder + plan, "caption": "間取り図（元の掲載）", "plan": True}])


MB_LNOTE = "米原市の空き家バンクは番地を出していないので、地図の円は{a}の中心に置いた。物件の場所そのものではない。距離は元の掲載にある駅・店までの距離を見てほしい。"

P = [
 # ---- 福井 ----
 fk(6, muni="鯖江市", place="上河端町", deal="売買", price=2550, price_text="2,550万円", built="1926年（大正15年）", year=1926, fa=None, ba=255.86, la=4683.94, cond=3,
    cnote="掲載の補修は「大幅な補修必要」", structure="木造平屋建", util="上水道、下水道、プロパンガス", annex="付属建物、駐車場",
    access="ハピライン鯖江駅まで2.0km、小学校0.8km", land_note="敷地は4,683.94㎡。県の古民家再生総合調査報告書と耐震改修計画書、設計事務所2社の改修提案書がついている",
    office="ハチドリ不動産株式会社", tel="0778-54-0017", no="問い合わせ番号24-24",
    must=["25500000円", "4683.94", "255.86", "1926年1月", "24-24", "大幅な補修必要"], setting="field", snote="上河端町の田園。高速のインターと市街地に近い",
    feats=["大正15年の平屋の古民家", "敷地4,683㎡", "改修提案書2案つき"],
    eye="1926年の平屋が、4,683㎡の敷地に建っている。県が古民家再生の調査をして、耐震補強の計画と概算まで出してある。設計事務所2社がギャラリーと茶房の改修案を出していて、どちらも工事費は数千万円の規模。家を買う値段より直す値段のほうが大きい家なので、調査報告書を先に読んでから見学すること。"),
 fk(7, muni="おおい町", place="本郷", deal="売買", price=1600, price_text="1,600万円", built="不明（県の古民家ナビ掲載）", year=None, fa=None, ba=220.79, la=806.0, cond=2,
    cnote="掲載の補修は「多少の補修必要」。風呂とトイレは直す必要あり", structure="木造2階建", util="汲み取り式トイレ", annex="",
    access="役場まで1.0km、小学校0.6km", land_note="県の古民家再生総合調査報告書と耐震改修計画書がついている",
    office="有限会社時岡不動産開発", tel="0770-77-0048", no="問い合わせ番号NO26",
    must=["16000000円", "806.00", "220.79", "NO26", "田の字の昔の家", "多少の補修必要"], setting="village", snote="おおい町本郷。役場と小学校が歩ける距離",
    feats=["田の字の間取り", "丸太の木組み", "役場まで1km"],
    eye="田の字に4部屋が並ぶ昔の間取りで、小屋組みは丸太を組んだまま。補修は多少で済むと書かれていて、手を入れるのは風呂とトイレ。建築年は書かれていないが、県の古民家ナビに載り、古民家としての調査報告書がある。役場まで1km、小学校まで600m。"),
 fk(23, muni="南越前町", place="今庄", deal="売買", price=350, price_text="350万円", built="1934年（昭和9年）", year=1934, fa=None, ba=127.93, la=284.29, cond=3,
    cnote="掲載の補修は「大幅な補修必要」", structure="木造2階建", util="上水道、汲み取り式トイレ、プロパンガス", annex="蔵",
    access="ハピライン今庄駅まで0.6km、小学校0.4km", land_note="重要伝統的建造物群保存地区（今庄宿）の中。外観を変えるときは町の許可がいる。改修提案書6案つき",
    office="株式会社みつぐはうす工房", tel="0778-45-1999", no="問い合わせ番号25-03-02",
    must=["3500000円", "284.29", "127.93", "1934年1月", "25-03-02", "重要伝統的建築物群保存地区"], setting="town", snote="北国街道の宿場町、今庄宿の町並み",
    feats=["昭和9年の町家、蔵つき", "今庄宿の重伝建地区", "350万円"],
    eye="1934年の町家が、北国街道の宿場町・今庄宿の重伝建地区に350万円で出ている。母屋の奥に蔵がある。設計事務所6社が民宿、工房とカフェ、住まいなどの改修案を出していて、工事費は1,700万〜3,800万円。重伝建地区は外観の改修に補助が出ることが多いので、町に先に聞いておくこと。"),
 fk(24, muni="越前市", place="矢放町", deal="賃貸", price=None, price_text="賃貸 月7万7,000円", built="1870年（明治3年）", year=1870, fa=None, ba=218.51, la=1023.79, cond=2,
    cnote="補修の欄はない。古家なので現状での引き渡し。ホームインスペクション済み", structure="木造2階建", rooms="7DK", util="上水道、汲み取り式トイレ、プロパンガス", annex="付属建物、駐車場",
    access="", land_note="敷地1,023.79㎡。改修提案書4案つき",
    office="まいほむ株式会社", tel="0776-50-2743", no="問い合わせ番号1",
    must=["77000円", "1023.79", "218.51", "1870年1月", "7DK", "ホームインスペクション済み"], setting="village", snote="越前市矢放町の集落",
    feats=["築約150年の7DK", "借りて住める古民家", "月7万7,000円"],
    eye="築約150年の7DKを月7万7,000円で借りられる。ホームインスペクション（建物の診断）が済んでいるので、傷みの場所は聞けばわかる。カフェ、共同のセカンドハウス、ライブハウス、通所介護の4案が出ていて、借りて使い方を試せる珍しい家。改修してよい範囲は貸主と先に決めておくこと。"),
 fk(25, muni="坂井市", place="三国町新保", deal="売買", price=250, price_text="250万円", built="1868年（明治元年）", year=1868, fa=None, ba=85.9, la=None, cond=3,
    cnote="掲載の補修は「大幅な補修必要」", structure="木造平屋建", rooms="3R", util="プロパンガス", annex="",
    access="バス停まで0.7km", land_note="明治元年に診療所として建てられた町家。改修提案書10案つき",
    office="まいほむ株式会社", tel="0776-50-2742", no="問い合わせ番号NO6-103",
    must=["2500000円", "85.90", "1869年1月", "NO6-103", "明治元年", "大幅な補修必要"], setting="town", snote="九頭竜川の河口、北前船で栄えた三国町新保の町並み",
    feats=["明治元年の町家", "元は診療所", "250万円"],
    eye="北前船が盛んだった明治元年に、診療所として建てられた平屋の町家。小ぶりで3部屋だが、築150年を超える造りが残る。大幅な補修が要る。設計事務所10社が民泊、食堂、住まい、店などの案を出していて、工事費は1,800万〜3,700万円。小さい家なので、どの案が自分の使い方に近いかを先に見比べるとよい。"),
 fk(76, muni="永平寺町", place="松岡志比堺", deal="売買", price=450, price_text="450万円", built="不明（県の古民家ナビ掲載）", year=None, fa=None, ba=179.17, la=238.01, cond=3,
    cnote="掲載の補修は「大幅な補修必要」", structure="木造2階建", util="上水道、下水道", annex="庭、駐車場",
    access="えちぜん鉄道 志比堺駅まで0.2km、小学校1.6km", land_note="市街化区域の工業地域（建ぺい率60％、容積率200％）。東側の道は幅約3m。古民家再生総合調査報告書つき",
    office="株式会社タッセイ", tel="0776-31-5150", no="問い合わせ番号R7-4",
    must=["4500000円", "238.01", "179.17", "R7-4", "工業地域", "大幅な補修必要"], setting="town", snote="松岡志比堺。駅まで200m",
    feats=["駅まで200mの古民家", "下水道つながり済み", "450万円"],
    eye="えちぜん鉄道の駅から200mの古民家。下水道はつながっている。大幅な補修が要り、県の古民家調査報告書がついているので、傷みの程度はそこで確かめられる。用途地域が工業地域なので、店や宿に変えるときにできることを町に聞いておくこと。"),
 fk(77, muni="あわら市", place="吉崎", deal="売買", price=280, price_text="280万円", built="不明（県の古民家ナビ掲載）", year=None, fa=None, ba=239.99, la=511.76, cond=3,
    cnote="掲載の補修は「大幅な補修必要」", structure="木造2階建", util="上水道、浄化槽", annex="蔵",
    access="バス停まで0.2km、小学校6.5km", land_note="古民家再生総合調査報告書つき",
    office="株式会社Ｍハウジング", tel="0776-58-3899", no="問い合わせ番号R7-5",
    must=["2800000円", "511.76", "239.99", "R7-5", "蔵が付属", "大幅な補修必要"], setting="village", snote="吉崎。蓮如の吉崎御坊のあった町",
    feats=["蔵つきの古民家", "敷地511㎡", "280万円"],
    eye="蔵つきの古民家が280万円。建物は240㎡近くあって大きい。補修は大幅に要る。小学校まで6.5km、中学校まで10kmと遠いので、子育て世帯は送り迎えまで考えておくこと。県の調査報告書で傷みの程度を先に読める。"),
 fk(79, muni="永平寺町", place="中島", deal="売買", price=500, price_text="500万円", built="不明（県の「ふくいの伝統的民家」認定）", year=None, fa=None, ba=253.39, la=776.75, cond=2,
    cnote="掲載の補修は「多少の補修必要」", structure="木造2階建", rooms="9DK", util="下水道、プロパンガス", annex="庭",
    access="えちぜん鉄道 越前竹原駅まで0.3km、病院0.2km、小学校1.5km", land_note="準都市計画区域（建ぺい率70％、容積率200％）。前の道は幅約5m、間口36.31m",
    office="株式会社ベストライン", tel="0776-52-2103", no="問い合わせ番号R7-3",
    must=["5000000円", "776.75", "253.39", "R7-3", "ふくいの伝統的民家", "9DK"], setting="village", snote="永平寺町中島。駅まで300m",
    feats=["「ふくいの伝統的民家」認定", "9DK、間口36m", "500万円"],
    eye="県の「ふくいの伝統的民家」に認定された家で、9DK。補修は多少で済むと書かれている。間口が36mあり、駅まで300m、病院まで200m。認定民家は県の改修補助の対象になることがあるので、補助の条件を県に聞いてから計画を立てること。"),
 fk(87, muni="若狭町", place="安賀里", deal="売買", price=60, price_text="60万円", built="1922年（大正11年）", year=1922, fa=None, ba=161.46, la=747.71, cond=3,
    cnote="掲載の補修は「大幅な補修必要」。家の中にトイレがなく、台所と浴室の修繕とトイレの新設が要る", structure="木造平屋建", util="上水道、下水道、井戸", annex="農地、付属建物、駐車場",
    access="JR若狭有田駅まで3.2km、小学校1.2km", land_note="農地つきのため農地法3条の申請が要る",
    office="有限会社 スリーム産業", tel="0770-62-1700", no="問い合わせ番号R8-5",
    must=["600000円", "747.71", "161.46", "1922年4月", "R8-5", "トイレ無し"], setting="village", snote="若狭町安賀里の集落",
    feats=["大正11年の平屋", "井戸と農地つき", "60万円"],
    eye="1922年の平屋が60万円。家の中にトイレがなく、台所と浴室も直す必要がある。下水道は来ているので、水回りをまとめて新しくする計画が立てやすい。井戸と農地がつく。農地の取得には農業委員会の許可が要るので、そこから段取りすること。"),
 fk(88, muni="若狭町", place="日笠", deal="売買", price=None, price_text="価格は応相談", built="1868年（明治元年）", year=1868, fa=183.42, ba=238.85, la=948.51, cond=1,
    cnote="掲載の補修は「補修は不要」", structure="木造平屋建（2階に4畳半が1室）", util="上水道、下水道", annex="土蔵（明治20年ごろ）、納屋、車庫（2台）",
    access="JR新平野駅まで0.7km", land_note="令和4年度「ふくいの伝統的民家」認定。農家住宅183.42㎡と土蔵・納屋・車庫の4棟",
    office="夢源建築有限会社", tel="0770-62-2001", no="問い合わせ番号R8-6",
    must=["948.51", "238.85", "1868年4月", "R8-6", "183.42", "補修は不要"], setting="village", snote="若狭町日笠。新平野駅まで700m",
    feats=["明治元年の農家住宅", "「ふくいの伝統的民家」認定", "補修不要とされている"],
    eye="明治元年の農家住宅に、明治20年ごろの土蔵と納屋、車庫がそろう4棟の構え。県の伝統的民家に認定されていて、補修は不要とされている。窓口は地元の建築会社で、移住や古民家の使い方の相談にも乗ると書いている。価格は相談なので、改修の範囲と一緒に話を持ち込むとよい。"),
 fk(92, muni="福井市", place="在田町", deal="売買", price=None, price_text="価格は応相談", built="明治30年ごろ（掲載の建築年月は1907年4月）", year=1907, fa=None, ba=300.82, la=1626.06, cond=2,
    cnote="補修の欄はない。主屋は比較的よい状態で、必要に応じて改修・修繕してきたと書かれている", structure="木造平屋建", util="上水道、下水道、プロパンガス", annex="長屋門、土蔵2棟、物置、隣の畑と倉庫（車庫）",
    access="", land_note="隣の畑も売買に含まれる。農地転用の許可を取れば駐車場にできる",
    office="ハチドリ不動産株式会社", tel="0778-54-0017", no="問い合わせ番号R8-7",
    must=["1626.06", "300.82", "1907年4月", "R8-7", "長屋門", "土蔵2棟"], setting="village", snote="福井市在田町の山あい",
    feats=["長屋門と土蔵2棟の屋敷", "傾斜を生かした庭園", "主屋は比較的良好"],
    eye="長屋門をくぐると、敷地の傾斜を生かした庭園の奥に主屋がある。土蔵が2棟。明治30年ごろの家で、これまで手を入れながら住み継いできたので、主屋の状態は比較的よいと書かれている。敷地は1,626㎡。屋敷ごと受け継ぐ家なので、門と蔵の屋根の傷みまで見て、維持の費用を見積もること。"),
 # ---- 滋賀 米原 ----
 dict(MB, key="ibuki-390/", no="おうちNo.390", id="shiga-maibara-390", place="伊吹地域", geo="米原市春照", area="伊吹地域（旧伊吹町）の春照", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1935年（昭和10年）", year=1935, fa=108.92, la=313.33, cond=3, cnote="掲載の修繕の要否は「大修繕」", structure="木造瓦葺2階建",
      util="公共下水道、プロパンガス、灯油ボイラー、水洗洋式トイレ", annex="車庫、駐車場2台", access="近江長岡駅まで5.5km、伊吹小学校まで約1.1km",
      land_note="令和5年から空き家", must=["108.92", "313.33", "昭和10年", "空き家番号 390", "大修繕"], setting="village", snote="伊吹山の西麓、姉川沿いの集落",
      feats=["昭和10年の木造瓦葺2階建て", "下水道つながり済み", "伊吹山の西麓"],
      eye="1935年の2階建てで、令和5年まで住まわれていた。下水道につながっていて、トイレは水洗。修繕は大きく要ると書かれている。伊吹山の西のふもと、姉川沿いの集落にあり、小学校まで1km余り。価格は載っていないので、まず対策会に聞くこと。",
      imgs=mb("2026/04/", "DSC01532.jpg", "7b7f3ad3c089cdecf9f22fe20f4a8785.png", ["DSC01481.jpg", "DSC014862.jpg", "DSC01496.jpg", "DSC01506.jpg", "DSC01491.jpg", "DSC01493.jpg", "DSC01513.jpg", "DSC015382.jpg"])),
 dict(MB, key="ibuki-302/", no="おうちNo.302", id="shiga-maibara-302", place="伊吹地域（姉川上流）", geo="米原市春照", area="伊吹地域（旧伊吹町）の春照", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1940年（昭和15年）", year=1940, fa=129.74, la=171.0, cond=3, cnote="掲載の修繕の要否は「大規模修繕」", structure="木造瓦葺2階建",
      util="公共下水道、プロパンガス、灯油ボイラー、洋式水洗トイレ（上水道は休止中）", annex="駐車場2台、家の前の物置（希望すれば対象）", access="近江長岡駅まで9.1km、伊吹小学校まで約4.8km",
      land_note="平成22年から空き家", must=["129.74", "171.00", "昭和15年", "空き家番号 302", "大規模修繕"], setting="woods", snote="姉川の上流、伊吹山の裏側の旧県道沿いの集落",
      feats=["昭和15年の木造瓦葺2階建て", "伊吹山の裏側の山里", "下水道つながり済み"],
      eye="1940年の2階建てが、伊吹山の裏側、姉川の上流の集落にある。駅まで9km、店まで6kmと、山の暮らしを選ぶ人向けの場所。平成22年から空いていて、修繕は大規模に要る。冬の雪は深いところなので、屋根と雪の落とし場所を見学で必ず見ること。",
      imgs=mb("2023/12/", "IMG_0575.jpg", "7e391327299297916b2abf5f69901996-1.png", ["IMG_0583.jpg", "IMG_0593.jpg", "IMG_0649.jpg", "IMG_0656.jpg", "IMG_0588.jpg", "IMG_0607.jpg", "IMG_0579.jpg"])),
 dict(MB, key="ibuki-190/", no="おうちNo.190", id="shiga-maibara-190", place="伊吹地域", geo="米原市春照", area="伊吹地域（旧伊吹町）の春照", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1939年ごろ（昭和14年ごろ）", year=1939, fa=79.33, la=493.01, cond=3, cnote="掲載の修繕の要否は「大修繕」。雨漏りと床の陥没がある", structure="木造草葺（カラートタン）平屋建",
      util="プロパンガス、電気給湯機、汲み取りトイレ（下水道は未接続、マスあり）", annex="隠居（28.92㎡）、外トイレ、物置、敷地内の畑", access="近江長岡駅まで6.7km、伊吹小学校まで約1.3km",
      land_note="前の道は里道3m", must=["79.33", "493.01", "昭和14年頃", "空き家番号 190", "雨漏れ"], setting="village", snote="伊吹山を正面に見る姉川沿いの山里", roof="草葺（カラートタンで覆う）",
      feats=["昭和14年ごろの茅葺き平屋", "伊吹山を正面に見る", "隠居と畑つき"],
      eye="茅葺きの屋根をトタンで覆った昭和14年ごろの平屋で、伊吹山を正面に見る。雨漏りと床の陥没があり、修繕は大きい。茅の上にトタンをかぶせた屋根は、小屋組みが残っていれば茅葺きに戻す道もある。隠居と敷地の畑がつく。",
      imgs=mb("2020/12/", "DSCN6551.jpg", "7e391327299297916b2abf5f69901996-1.png", ["DSCN6555.jpg", "DSCN6557.jpg", "DSCN6565.jpg", "DSCN6568.jpg", "DSCN6585.jpg", "DSCN6583.jpg"])),
 dict(MB, key="santou-375/", no="おうちNo.375", id="shiga-maibara-375", place="山東地域", geo="米原市長岡", area="山東地域（旧山東町）の長岡", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1927年（昭和2年）", year=1927, fa=176.85, la=628.09, cond=2, cnote="掲載の修繕の要否は「中修繕」", structure="木造瓦葺2階建",
      util="公共下水道、プロパンガス、灯油ボイラー、水洗洋式トイレ", annex="車庫兼物置、庭", access="近江長岡駅まで2.4km、大東中学校まで約0.8km",
      land_note="令和4年から空き家。前の市道は2.5m", must=["176.85", "628.09", "昭和2年", "空き家番号 375", "中修繕"], setting="field", snote="国道365号の南西、伊吹山を一望できる田園の集落",
      feats=["昭和2年の木造瓦葺2階建て", "伊吹山を一望", "修繕は中くらい"],
      eye="1927年の2階建てで、田んぼ越しに伊吹山が見える。修繕は中くらいとされ、下水道はつながっている。駅まで2.4km、中学校まで800m。前の市道が2.5mと狭いので、工事車両がどこまで入れるかを見ておくこと。",
      imgs=mb("2025/11/", "IMG_9039.jpg", "7b7f3ad3c089cdecf9f22fe20f4a8785-1.png", ["IMG_9110.jpg", "IMG_9140.jpg", "IMG_9060.jpg", "IMG_9149.jpg", "IMG_9063.jpg", "IMG_9054.jpg", "IMG_9125.jpg"])),
 dict(MB, key="santou-372/", no="おうちNo.372", id="shiga-maibara-372", place="柏原（山東地域）", geo="米原市柏原", area="山東地域の柏原", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1938年（昭和13年）、昭和59年に手を入れている", year=1938, fa=120.65, la=378.19, cond=3, cnote="掲載の修繕の要否は「大修繕」", structure="木造瓦葺2階建",
      util="プロパンガス、灯油ボイラー、和式汲み取りトイレ（下水道は未接続、マスあり）", annex="物置、車庫、隠居、庭、農地", access="柏原駅まで0.6km、柏原小学校まで約0.2km",
      land_note="前の道は2.0m。駐車は1台程度", must=["120.65", "378.19", "昭和13年", "空き家番号 372", "大修繕"], setting="town", snote="中山道の柏原宿の近く。駅・診療所・小学校が歩ける",
      feats=["昭和13年の木造瓦葺2階建て", "中山道の柏原", "駅まで600m"],
      eye="1938年の2階建てが、中山道の柏原宿のそばにある。駅まで600m、小学校と診療所まで200mと、車がなくても暮らせる場所。修繕は大きく、トイレは汲み取り。前の道が2mと狭く車は1台程度なので、車の置き場をどうするかを先に考えること。",
      imgs=mb("2025/11/", "IMG_8488.jpg", "7e391327299297916b2abf5f69901996-2.jpg", ["IMG_8496.jpg", "IMG_8507.jpg", "IMG_8530.jpg", "IMG_8525.jpg", "IMG_8513.jpg", "IMG_8516.jpg", "IMG_8571.jpg"])),
 dict(MB, key="oumi-107/", no="おうちNo.107", id="shiga-maibara-107", place="近江地域", geo="米原市顔戸", area="近江地域（旧近江町）の顔戸", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1928年（昭和3年）、昭和48年に隠居を増築", year=1928, fa=191.73, la=497.65, cond=1, cnote="掲載の修繕の要否は「不要」", structure="木造瓦葺2階建",
      util="公共下水、プロパンガス、水洗洋式トイレ", annex="隠居、庭、農地、駐車場5台", access="田村駅まで0.9km、坂田小学校まで約1.8km",
      land_note="県道長浜近江線（旧国道8号）に面する", must=["191.73", "497.65", "昭和3年", "空き家番号 107", "旧国道沿いの邸宅"], setting="town", snote="旧国道8号沿いの邸宅",
      feats=["昭和3年の邸宅", "修繕は不要とされている", "車5台、庭つき"],
      eye="旧国道沿いに建つ1928年の邸宅で、修繕は不要とされている。下水道につながり、トイレは水洗。庭があり車は5台置ける。昭和48年に隠居を足してあるので、母屋と隠居で二世帯や店と住まいに分ける使い方ができる。",
      imgs=mb("2022/03/", "DSCN4426.jpg", "7e391327299297916b2abf5f69901996.png", ["DSCN4431.jpg", "DSCN4438.jpg", "DSCN4450.jpg", "DSCN4482.jpg", "DSCN4459.jpg", "DSCN4476.jpg", "DSCN4433.jpg"])),
 dict(MB, key="maibara-398/", no="おうちNo.398", id="shiga-maibara-398", place="米原地域", geo="米原市米原", area="米原地域の米原", deal="売買", price=None, price_text="価格は窓口で確認",
      built="1949年（昭和24年）、昭和54年に手を入れている", year=1949, fa=144.94, la=644.0, cond=3, cnote="掲載の修繕の要否は「大修繕」", structure="木造瓦葺2階建",
      util="プロパンガス、灯油風呂、汲み取りトイレ（下水道は未接続、マスあり。上水道は休止中）", annex="付属建物2棟、庭、農地、別の地番の車庫", access="米原駅まで1.4km、米原小学校まで約1.9km",
      land_note="別の地番の車庫も一緒に買ってほしいという希望", must=["144.94", "644.00", "昭和24年", "空き家番号 398", "大修繕"], setting="town", snote="米原駅東口の近く。彦根にも出やすい",
      feats=["昭和24年の木造瓦葺2階建て", "新幹線の米原駅まで1.4km", "敷地644㎡"],
      eye="1949年の2階建てで、新幹線の米原駅まで1.4km。東京や大阪へ通いながら古い家に住みたい人には、この近さは大きい。修繕は大きく、下水道はまだつないでいない。敷地644㎡に付属の建物が2棟と畑。",
      imgs=mb("2026/11/", "DSC02164.jpg", "7b7f3ad3c089cdecf9f22fe20f4a8785-3.png", ["DSC02165.jpg", "DSC02170.jpg", "DSC02173.jpg", "DSC02177.jpg", "DSC02181.jpg", "DSC02184.jpg", "DSC02195.jpg", "DSC02175.jpg"])),
 dict(MB, key="maibara-274/", no="おうちNo.274", id="shiga-maibara-274", place="醒井（米原地域）", geo="米原市醒井", area="中山道醒井宿のある醒井", deal="賃貸", price=None, price_text="賃貸（家賃は窓口で確認）",
      built="1927年（昭和2年）", year=1927, fa=133.88, la=651.22, cond=3, cnote="掲載の修繕の要否は「大修繕」（入居者負担）", structure="木造瓦葺2階建",
      util="プロパンガス、簡易水洗（汲み取り）トイレ（下水道は未接続、マスあり）", annex="物置、庭、駐車場5台程度（有料）。別宅は対象外", access="醒ヶ井駅まで0.6km、河南小学校まで約0.9km",
      land_note="県道（中山道）に面する", must=["133.88", "651.22", "昭和2年", "空き家番号 274", "賃貸希望"], setting="town", snote="中山道の宿場町、醒井宿",
      feats=["昭和2年の家を借りられる", "中山道の醒井宿", "駅まで600m"],
      eye="中山道の宿場町、醒井宿に建つ1927年の家を借りられる。駅まで600m。修繕は大きく、その費用は借りる側の負担になる。直したぶんを家賃でどう見てもらえるか、契約の年数と一緒に貸主と話をつけてから手を入れること。",
      imgs=mb("2023/05/", "IMG_7032.jpg", "50717bb462d472a4f3c364c8f428ed6c.png", ["IMG_7080.jpg", "IMG_7011.jpg", "IMG_7018-1.jpg", "IMG_7042.jpg", "IMG_7050.jpg", "IMG_7066.jpg", "IMG_7074.jpg"])),
 dict(MB, key="santou-408/", no="おうちNo.408", id="shiga-maibara-408", place="山東地域", geo="米原市長岡", area="山東地域（旧山東町）の長岡", deal="売買・賃貸", price=None, price_text="価格・家賃は窓口で確認",
      built="1923年（大正12年）、昭和38年の建物もある", year=1923, fa=222.02, la=634.7, cond=2, cnote="掲載の修繕の要否は「中修繕」。風呂は使えない", structure="木造瓦葺2階建、平屋建て",
      util="プロパンガス、和式汲み取りトイレ（下水道は未接続、マスなし）", annex="隠居、蔵、車庫、庭、農地", access="近江長岡駅まで4.4km、大原小学校まで約1.7km",
      land_note="平成11年から空き家。延床222.02㎡は母屋", must=["222.02", "634.70", "大正12年", "空き家番号 408", "中修繕"], setting="field", snote="伊吹山のふもとの田園",
      feats=["大正12年の母屋、蔵と隠居つき", "売買も賃貸も相談できる", "伊吹山麓の田園"],
      eye="大正12年の母屋に、隠居と蔵と車庫がつく。母屋だけで222㎡ある。修繕は中くらいとされているが、平成11年から空いていて風呂は使えない。下水道のマスもまだないので、水回りは一から考えること。売買でも賃貸でも相談できる。",
      imgs=mb("2026/11/", "IMG_0589-1.jpg", "madori-2.png", ["IMG_0627-1.jpg", "IMG_0550-1.jpg", "IMG_0544-1.jpg", "IMG_0536-1.jpg", "IMG_0535-1.jpg", "IMG_0560-1.jpg", "IMG_0608-1.jpg", "IMG_0583-1.jpg"])),
 # ---- 滋賀 日野 ----
 dict(HINO, key="189gaiyou.pdf", no="物件番号189", id="shiga-hino-189", place="松尾", deal="売買", price=500, price_text="500万円",
      built="不明（町の資料に「古民家です」）", year=None, fa=177.0, la=989.9, cond=3, cnote="修繕が必要（床・建具・屋根・水回り設備など）。下水道の接続も要る", structure="木造瓦葺平屋建",
      util="上水道、プロパンガス、汲み取りトイレ、ガスボイラーのタイル風呂", annex="土蔵2階建、庭、家庭菜園、畑228㎡、駐車3台程度", access="近江鉄道 日野駅まで約3.3km、バス停まで約0.7km",
      land_note="市街化調整区域。土地に畑228㎡を含み、取得には農地の許可が要る", must=["177", "989.9", "500万円", "189", "古民家です", "土蔵2階建"], setting="village", snote="日野町松尾。役場まで約1.2km",
      feats=["古民家の平屋", "2階建ての土蔵つき", "500万円"],
      eye="町の資料に「古民家です」とある平屋で、2階建ての土蔵がつく。床、建具、屋根、水回りと、直すところは一通りある。役場まで1.2km、スーパーまで700m。敷地は約990㎡で畑もある。下水道の接続費用を見積もりに入れておくこと。",
      pdf_photos=True, plan_pdf=HN + "189madori.pdf"),
 dict(HINO, key="188gaiyou.pdf", no="物件番号188", id="shiga-hino-188", place="別所", deal="売買", price=600, price_text="600万円",
      built="不詳（町の資料に「古民家のため」とある）", year=None, fa=194.0, la=727.0, cond=2, cnote="即入居できるが多少の修繕は要る（町の資料による）", structure="木造平屋建", rooms="8DK",
      util="上水道、個別プロパンガス、水洗トイレ、ガスボイラー", annex="駐車スペース、畑327㎡", access="近江鉄道 日野駅まで約1.5km、町営バス「別所」停まで徒歩1分",
      land_note="市街化調整区域。宅地400㎡と畑327㎡。現状のままの取引", must=["194", "727", "600万円", "188", "古民家のため", "8DK"], setting="village", snote="日野町別所。日野駅まで約1.5km",
      feats=["古民家の平屋8DK", "すぐ住めて修繕は少し", "日野駅まで1.5km"],
      eye="8DKの古民家の平屋で、すぐ入居できると町が書いている。修繕は数か所。トイレは水洗。駅まで1.5km、バス停まで徒歩1分。家具が少し残っているので、使うか処分するかを売主と相談すること。",
      pdf_photos=True, plan_pdf=HN + "188madori.pdf"),
]

SRC = {"fk_pref": "fk_pref", "sg_maibara": "sg_maibara", "sg_hino": "sg_hino"}
CREDIT = {"fk_pref": "ふくい空き家情報バンク（福井県）", "sg_maibara": "恋する空き家プロジェクト（米原市空家・空地バンク）", "sg_hino": "日野町 空き家・空き地情報登録制度"}


def raw(src, key):
    d = json.loads((RAW / f"{SRC[src]}.json").read_text(encoding="utf-8"))
    for r in d["details"]:
        if r["url"].rstrip("/").endswith(key.rstrip("/")):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    for k in ("fa", "la", "ba"):
        if q.get(k) and not (k == "fa" and q["src"] == "fk_pref"):
            assert f'{q[k]:.2f}'.rstrip("0").rstrip(".") in bz, (q["id"], k)


def fk_imgs(q, r):
    urls = [u for u in r.get("imgs", []) if f"/storage/item/{q['fkno']}/now/" in u]
    pi = FK_PLAN.get(q["fkno"], [])
    out = [{"url": u, "caption": ""} for i, u in enumerate(urls) if i not in pi]
    for i in pi:
        out.append({"url": urls[i], "caption": "間取り図（元の掲載）", "plan": True})
    return out


def main():
    import os
    global P
    if os.environ.get("ONLY"):
        P = [q for q in P if q["pref"] == os.environ["ONLY"]]
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    for q in P:
        if q["src"] == "fk_pref":
            q["id"] = f"fukui-{q['fkno']}"
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = raw(q["src"], q["key"])
        check(q, r["body"])
        place = re.sub(r"（.*?）", "", q["place"])
        geo = q["pref"] + (q.get("geo") or (q["muni"] + place))
        lnote = q.get("land_note", "")
        if q.get("ba"):
            lnote = (f"建築面積{q['ba']:g}㎡（延床面積は掲載なし）。" if not q.get("fa") else f"建築面積{q['ba']:g}㎡。") + lnote
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q.get("structure", "木造"), "roof": q.get("roof", ""), "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q.get("rooms", ""),
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": "資料に記載なし。地図で確認", "beams": "", "land_note": lnote, "law": "", "checked": C}
        if r["url"].lower().endswith(".pdf"):
            p["pdf"] = r["url"]
        if q["src"] == "sg_hino":
            p["list_url"] = "https://www.town.shiga-hino.lg.jp/0000002170.html"
        if q.get("area"):
            p["loc_note"] = MB_LNOTE.format(a=q["area"])
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if q.get("pdf_photos"):
            ph = {"pdf": r["url"], "plan_pages": [q["plan_pdf"]]}
        elif q["src"] == "fk_pref":
            ph = {"images": fk_imgs(q, r)}
            if q["fkno"] in FK_CARD:
                card = [l[1] for l in r.get("links", []) if "registration-card" in l[1]]
                ph["plan_pages"] = card[:1]
                ph["plan_page_nums"] = FK_CARD[q["fkno"]]
        else:
            ph = {"images": q["imgs"]}
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の物件ページ", credit_url=r["url"], geo_q=geo)
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("fukui_shiga", len(P))


if __name__ == "__main__":
    main()
