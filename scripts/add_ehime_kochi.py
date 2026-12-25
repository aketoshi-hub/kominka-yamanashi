"""愛媛県・高知県の古民家を足す（12/25 の毎日2県）。
愛媛：県の移住サイト（えひめ移住ネット）はJS描画で読めないので、市町のサイトをたどった。
  久万高原町（町の空き家バンク、協議中は外す）と松野町（町の空き家バンク一覧に載っているもの）。
高知：県の移住ポータル「高知家で暮らす。」の住まい・空き家情報（102件）から各市町のページ・物件資料をたどった。
  佐川町（物件資料PDF）・香美市（空き家物件シートPDF）・香南市（物件ページ＋写真PDF）。
値は data/raw/banks/{eh_kuma,eh_matsuno,kc_sakawa,kc_pdf,kc_muni}.json の本文から手で写し、check() で確かめる。
  python3 scripts/add_ehime_kochi.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
C = "2026-12-25"
Z = lambda s: unicodedata.normalize("NFKC", s)

KU = dict(pref="愛媛県", muni="久万高原町", gun="上浮穴郡", src="eh_kuma", office="久万高原町まちづくり戦略課（移住・定住促進係）", tel="0892-21-1116")
MA = dict(pref="愛媛県", muni="松野町", gun="北宇和郡", src="eh_matsuno", office="松野町役場ふるさと創生課", tel="0895-42-1116")
SA = dict(pref="高知県", muni="佐川町", gun="高岡郡", src="kc_sakawa", office="佐川町役場まちづくり推進課", tel="0889-22-7740", list_url="https://www.town.sakawa.lg.jp/life/dtl.php?hdnKey=1336")
KA = dict(pref="高知県", muni="香美市", gun="", src="kc_kami", bank="kc_pdf", office="NPO法人いなかみ（香美市の空き家バンク窓口）", tel="0887-52-8606", list_url="https://www.city.kami.lg.jp/site/akiya/akiya.html")
KO = dict(pref="高知県", muni="香南市", gun="", src="kc_konan", bank="kc_muni", office="香南市住宅政策課", tel="0887-57-7536")
U_UNK = "元の資料では建築年が「不詳」。古民家として登録されている"

P = [
 dict(KU, id="ehime-kumakogen-256", key="/25868.html", place="直瀬", no="No.256", deal="売買", price=70, price_text="70万円", built="1868年（明治元年）", year=1868,
      fa=None, la=294, cond=3, cnote="床と雨漏りなどの修繕が要る（掲載による）", structure="木造平屋建", rooms="間取り図のとおり",
      util="上水道（休止中）、汲み取りトイレ（別棟）、薪の風呂（別棟）、ガスコンロ", annex="車庫1台、倉庫、畑113㎡、田2,960㎡", access="久万高原町役場から車で約20分",
      land_note="家屋は未登記。登記費用は買う人の負担。家財はそのまま引き渡し。田畑を買うには農地法の手続きが要る", hazard="町の掲載では災害警戒区域に該当なし",
      must=["No.256", "70万円", "明治元年", "294", "直瀬"], setting="field", snote="久万高原町直瀬。山あいの田んぼの中", feats=["明治元年の平屋", "田と畑つき", "70万円"],
      eye="明治元年の平屋に、田が3,000㎡と畑がつく。山に囲まれた高原の田んぼの中。床と雨漏りを直す前提で70万円。家は未登記なので、登記の段取りを窓口で聞いておくこと。",
      img=["https://www.kumakogen.jp/uploaded/image/9046.JPG", "https://www.kumakogen.jp/uploaded/image/9047.JPG", "https://www.kumakogen.jp/uploaded/image/9050.JPG", "https://www.kumakogen.jp/uploaded/image/9049.JPG"],
      plan_pdf="https://www.kumakogen.jp/uploaded/attachment/14598.pdf"),
 dict(MA, id="ehime-matsuno-42", key="/17998.html", place="目黒", no="No.42", deal="売買", price=550, price_text="550万円（農地・山林込み、分割払い可）", built="築100年程度（掲載による）", year=1926,
      fa=117.11, la=390.79, cond=2, cnote="現状のまま引き渡し。家財の処分は相談（掲載による）", structure="木造瓦葺平屋建て", rooms="和室4部屋",
      util="町の水道、汲み取りトイレ（別棟）、薪の風呂（別棟）、プロパンガス、ケーブルテレビ", annex="倉庫、畑約8,000㎡、山林約90,000㎡", access="松野町の目黒地区（滑床渓谷のある地区）",
      land_note="農地の売買には農業委員会への届出が要る（掲載による）", hazard="資料に記載なし。地図で確認",
      must=["No.42", "550万円", "築100年", "117.11", "390.79", "目黒"], setting="woods", snote="松野町目黒。四万十川の支流と山に囲まれた集落", feats=["築100年ほどの平屋", "畑8,000㎡と山林9haつき", "分割払いができる"],
      eye="築100年ほどの平屋に、畑8,000㎡と山林9haがまとめてつく。山ごと暮らしを始めたい人向け。風呂とトイレは別棟の薪と汲み取り。550万円で、分割払いにも応じてもらえる。",
      img=["https://www.town.matsuno.ehime.jp/uploaded/image/10857.JPG", "https://www.town.matsuno.ehime.jp/uploaded/image/10858.JPG", "https://www.town.matsuno.ehime.jp/uploaded/image/10859.JPG", "https://www.town.matsuno.ehime.jp/uploaded/image/10860.JPG"],
      plan_pdf="https://www.town.matsuno.ehime.jp/uploaded/attachment/7307.pdf"),
 dict(MA, id="ehime-matsuno-12", key="/7920.html", place="吉野", no="No.012", deal="売買", price=120, price_text="120万円（山林とセット）", built="築100年程度と築50年程度の2棟続き（掲載による）", year=1926,
      fa=None, la=None, cond=2, cnote="家財はすべてそのまま引き渡し（掲載による）", structure="木造2階建て瓦ぶき", rooms="1階 洋間約12畳・和室8・6・3畳、2階 洋室約10畳",
      util="井戸水、電気、プロパンガス、汲み取りトイレ（洋式）、電気温水の風呂", annex="山林1,227㎡。駐車は歩いて1分の空き地（有料）", access="JR予土線 吉野生駅まで歩いて8分",
      land_note="山林とのセット売りで、土地と家だけは買えない。登記・契約費用は買う人の負担（掲載による）", hazard="資料に記載なし。地図で確認",
      must=["No.012", "120万円", "築100年", "築50年", "吉野"], setting="village", snote="松野町吉野。広見川の吉野橋を渡ってすぐ", feats=["築100年ほどの棟がある家", "駅まで歩いて8分", "120万円"],
      eye="正面右手が築100年ほど、左手が築50年ほどの2棟がつながった家。吉野生駅まで歩いて8分で、日当たりがいい。山林とセットで120万円。古い棟の傷み具合は内覧で確かめること。",
      img=["https://www.town.matsuno.ehime.jp/uploaded/image/3137.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3139.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3141.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3142.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3143.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3144.jpg"],
      plan_pdf="https://www.town.matsuno.ehime.jp/uploaded/attachment/5788.pdf"),
 dict(MA, id="ehime-matsuno-14", key="/7985.html", place="松丸", no="No.014", deal="売買", price=195, price_text="195万円（土地建物、応相談）", built="大正時代（2階は昭和に増築）", year=1920,
      fa=None, la=246.88, cond=1, cnote="目立った傷みはない。家財が多く残り、希望すれば譲ってもらえる（掲載による）", structure="木造2階建て瓦ぶき", rooms="1階 洋室4.5・和室8・6・4.5、2階 4.5畳2間",
      util="上水道、プロパンガス、簡易水洗トイレ（洋式）、浄化槽なし", annex="庭、倉庫。家の前の倉庫は別売り（96万円）", access="役場やスーパーまで歩ける松丸の町なか",
      land_note="価格は買う人の希望に沿って決める（掲載による）", hazard="資料に記載なし。地図で確認",
      must=["No.014", "1950000", "大正", "246.88", "松丸"], setting="town", snote="松野町松丸。石灯籠のある庭", feats=["大正の純和風の家", "傷みが少ない", "役場やスーパーが歩ける"],
      eye="大正の家で、石灯籠のある庭に、掘りごたつや文机、桐箪笥まで残る。目立った傷みはなく、すぐ暮らせる。役場もスーパーも歩いて行ける町なか。前の倉庫は別に96万円。",
      img=["https://www.town.matsuno.ehime.jp/uploaded/image/3123.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3124.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3125.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3126.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3127.jpg", "https://www.town.matsuno.ehime.jp/uploaded/image/3128.jpg"],
      plan_pdf="https://www.town.matsuno.ehime.jp/uploaded/attachment/3600.pdf"),
 dict(MA, id="ehime-matsuno-27", key="/9959.html", place="吉野", no="No.27", deal="売買・賃貸", price=80, price_text="売却80万円／賃貸 月2万円（相談可）", built="1925年（大正14年、昭和に増築）", year=1925,
      fa=156.21, la=693.52, cond=3, cnote="2階は雨漏りで使えない。屋根は応急処置のみで修繕が要る。風呂とトイレへは土間（外）を通る（掲載による）", structure="木造2階建て瓦ぶき", rooms="1階 和室4.5・6・10帖、台所、2階 洋間2間",
      util="電気、ガス（設置が要る）、汲み取りトイレ、光回線（ONU）あり", annex="隣に倉庫、畑", access="松野町吉野の上在組。目の前に田園",
      land_note="修繕費の負担は相談", hazard="建物は土砂災害特別警戒区域（レッドゾーン）、敷地は警戒区域（イエローゾーン）の指定あり。裏の斜面には町のコンクリート擁壁がある（掲載による）",
      must=["No.27", "80万円", "20000円", "大正14年", "693.52", "156.21"], setting="village", snote="松野町吉野。家の前に田んぼが広がる", feats=["大正14年の2階建て", "80万円、月2万円でも借りられる", "目の前に田園風景"],
      eye="大正14年の家で、目の前に田んぼが広がる。80万円で買え、月2万円で借りることもできる。2階は雨漏りで使えず、建物は土砂災害のレッドゾーンにかかる。直す費用と安全の両方を確かめてから。元の掲載に間取り図はない。",
      img=["https://www.town.matsuno.ehime.jp/uploaded/image/%d.jpg" % n for n in (4897, 4898, 4899, 4902, 4903, 4904, 4906, 4907, 4909)], plan_pdf=None),
 dict(SA, id="kochi-sakawa-49", key="fid=16355", place="黒原", no="物件No.49", deal="売買", price=300, price_text="300万円", built="1869年（明治2年）", year=1869,
      fa=59.50, la=474.29, cond=3, cnote="改修が要る（資料による）", structure="木造", rooms="3DK",
      util="上水道、浄化槽、プロパンガス、ガスの風呂", annex="納屋、屋外便所、五右衛門風呂、畑、池、庭", access="JR西佐川駅から車で9分、原バス停まで歩いて8分",
      land_note="ペット可", hazard="資料に記載なし。地図で確認",
      must=["No.49", "300万円", "明治2年", "59.50", "474.29", "黒原"], setting="village", snote="佐川町黒原（黒岩地区）の静かな集落", feats=["明治2年の古民家", "五右衛門風呂と池のある敷地", "畑と納屋つき"],
      eye="明治2年の小さな古民家で、敷地には五右衛門風呂と池、畑と納屋がある。静かな集落の中。母屋は59㎡と小ぶりなので、一人か二人で暮らすのに合う。改修は要る。"),
 dict(SA, id="kochi-sakawa-76", key="fid=16369", place="黒原", no="物件No.76", deal="売買", price=350, price_text="350万円", built="1950年（昭和25年）", year=1950,
      fa=141.53, la=467.01, cond=2, cnote="改修が要る（入居者負担）", structure="木造", rooms="7DK（土間のキッチン）",
      util="上水道、汲み取りトイレ、プロパンガス、灯油の風呂", annex="倉庫、駐車場", access="集落活動センター前のバス停から歩いて1分、JR西佐川駅から車で10分",
      land_note="ペット可", hazard="資料に記載なし。地図で確認",
      must=["No.76", "350万円", "昭和25年", "141.53", "467.01", "黒原"], setting="village", snote="佐川町黒原。くろいわ集落活動センターのそば", feats=["土間キッチンの古民家", "7DKで部屋数が多い", "日当たりがいい"],
      eye="昭和25年の家で、古民家らしい土間のキッチンが残る。7DKと部屋が多く、2階にも和室がある。集落活動センターのそばで、バス停は目の前。改修は自分持ち。"),
 dict(SA, id="kochi-sakawa-87", key="fid=17604", place="甲", no="物件No.87", deal="賃貸・売買", price=None, price_text="月4万円（賃貸）／売買は要相談", built="1885年（明治18年）", year=1885,
      fa=82.34, la=160.34, cond=2, cnote="改修が要る（資料による）", structure="木造", rooms="8K（1階・2階）",
      util="上水道、汲み取りトイレ、プロパンガス、ガスの風呂", annex="倉庫。駐車場なし", access="JR佐川駅まで歩いて4分、郵便局前バス停まで歩いて2分",
      land_note="ペット可", hazard="資料に記載なし。地図で確認",
      must=["No.87", "40000円", "明治18年", "82.34", "160.34"], setting="town", snote="佐川町の中心部。駅もスーパーも近い", feats=["明治18年の町なかの家", "佐川駅まで歩いて4分", "借りても買ってもいい"],
      eye="明治18年の家で、佐川の町の真ん中にある。駅まで歩いて4分で、車がなくても暮らせる。月4万円で借りられ、買う相談もできる。駐車場はないので、車は近くで探すこと。"),
 dict(KA, id="kochi-kami-177", key="49642.pdf", place="香北町韮生野", no="物件No.177", deal="売買", price=1300, price_text="1,300万円", built="1868年（明治元年、明治38年・大正元年・昭和52年に建て増し）", year=1868,
      fa=152.04, la=863.88, cond=3, cnote="大幅な補修が要る。リフォームを重ねながら住み継がれてきた（資料による）", structure="木造（車庫は鉄骨ブロック造）", rooms="13DK（母屋と離れ）",
      util="簡易水道、水洗トイレ（下水）、プロパンガス", annex="離れ（2階建て）、納屋、シャッターつき車庫、家庭菜園にできる空き地、駐車2〜3台", access="香北町の中心集落",
      land_note="家財の処分は今の持ち主の負担（処分不要なら値引きの相談可）。契約時は宅建業法にもとづく仲介手数料がかかる（香美市の掲載による）", hazard="資料に記載なし。地図で確認",
      must=["No.177", "1300万", "明治元年", "863.88", "152.04", "香北町"], setting="village", snote="香美市香北町の中心集落。日当たりがいい", feats=["明治元年からの家", "母屋と離れで13DK", "広い敷地と菜園の場所"],
      eye="明治元年に建ち、明治・大正・昭和と建て増しながら住み継がれた家。母屋と離れで13DKあり、敷地は860㎡と広い。大きく直す前提なので、1,300万円に改修費を足して考えること。"),
 dict(KA, id="kochi-kami-186", key="51317.pdf", place="香北町白石", no="物件No.186", deal="賃貸", price=None, price_text="月5万円（賃貸、敷金・礼金・仲介手数料が各1か月分）", built="不明", year=None,
      fa=76.03, la=876.76, cond=2, cnote="主の建物は耐震補強工事済み。設備は今のままでの貸し出し（資料による）", structure="木造", rooms="6K（和室4.5×3、板間3・4.5×2、囲炉裏の間、土間台所）",
      util="簡易水道・井戸、汲み取りトイレ、プロパンガス、薪の風呂", annex="土蔵、納屋（貸し出しは別に相談）、約100m先の空き地に3〜4台", access="市の中心から車で約30分",
      land_note=U_UNK + "。外飼いならペット可", hazard="土砂災害特別警戒区域（レッドゾーン）内（資料による）",
      must=["No.186", "50000円", "876.76", "76.03", "白石"], setting="woods", snote="香美市香北町白石。縁側から物部川が見える", feats=["囲炉裏の間のある古民家", "縁側から物部川を望む", "耐震補強済み"],
      eye="囲炉裏の間と土間台所、土蔵が残る古民家を月5万円で借りられる。縁側から物部川が見え、夏も風が通る。母屋は耐震補強済み。ただ土砂災害のレッドゾーンにあるので、そこは承知の上で。"),
 dict(KA, id="kochi-kami-163", key="51871.pdf", place="香北町岩改", no="物件No.163", deal="売買", price=280, price_text="280万円", built="不明", year=None,
      fa=79.33, la=678.59, cond=3, cnote="床などに傷みがあり大幅な改修が要る。母屋と蔵の瓦屋根は葺き替え済み（資料による）", structure="木造", rooms="7K（和室約25畳分、土間キッチン、離れの土蔵に板の間）",
      util="簡易水道、簡易水洗・汲み取りトイレ（別棟）、プロパンガス、薪の風呂", annex="土蔵（離れ）、敷地下段に駐車2台、菜園", access="市の中心から車で約30分",
      land_note=U_UNK, hazard="敷地の一部が土砂災害警戒区域（イエローゾーン）（資料による）",
      must=["No.163", "280万", "678.59", "79.33", "岩改"], setting="village", snote="香美市香北町岩改。車道から一段上がった広い敷地", feats=["屋根を葺き替えた古民家", "土蔵つき", "680㎡の敷地と菜園"],
      eye="車道から一段上がった広い敷地の古民家で、母屋と蔵の瓦はもう葺き替えてある。和室はふすまで25畳分つながる。床の傷みが大きく、中は大きく直す前提。280万円。"),
 dict(KO, id="kochi-konan-33", key="/4354.html", place="夜須町", no="No.33", deal="売買", price=600, price_text="600万円", built="1914年（大正3年、昭和47年増改築）", year=1914,
      fa=195.82, la=431.57, cond=3, cnote="住むには大修繕が要る。風呂はない（掲載による）", structure="木造2階建て", rooms="7DK",
      util="上水道、プロパンガス、浄化槽（洋式トイレ）。風呂なし", annex="庭、倉庫、納屋、駐車2台", access="夜須駅まで350m、スーパーまで歩いて2分、ヤ・シィパークの近く",
      land_note="利用登録には移住相談が要る（掲載による）", hazard="資料に記載なし。地図で確認（避難タワーまで150m）",
      must=["No.33", "600万円", "大正3年", "431.57", "195.82", "夜須町"], setting="town", snote="香南市夜須町。駅も海水浴場も近い", feats=["大正3年の元料亭", "玄関ホールと2つの階段", "海と駅の近く"],
      eye="大正3年の日本家屋で、元は料亭。広い玄関ホールと2か所の階段が残り、2階はふすまで仕切った部屋が並ぶ。駅も海も近い。風呂がなく大修繕が要るので、宿や店にする構想と合わせて考えたい家。",
      pdf="https://www.city.kochi-konan.lg.jp/material/files/group/17/2544_2.pdf", plan_pdf="https://www.city.kochi-konan.lg.jp/material/files/group/17/2544_1.pdf"),
]

CREDIT = {"eh_kuma": "久万高原町空き家バンク", "eh_matsuno": "松野町空き家バンク", "kc_sakawa": "佐川町空き家バンク", "kc_kami": "香美市空き家情報", "kc_konan": "香南市空き家バンク"}
PLAN_PAGE = {"kc_sakawa": 0, "kc_kami": 1}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        if r["url"].endswith(key):
            return r
    raise KeyError(key)


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "").replace("，", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    assert not re.search(r"協議中|交渉中|商談中|成約", bz[:3000]), q["id"]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q.get("bank", q["src"])), q["key"])
        check(q, r["body"])
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": q["no"],
             "url": q.get("list_url") or r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        if q.get("list_url"):
            p["pdf"] = r["url"]
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        ph = {}
        if q["src"] in PLAN_PAGE:
            ph.update(pdf=r["url"], plan_pages=[r["url"]], plan_page_nums=[PLAN_PAGE[q["src"]]])
        elif q.get("pdf"):
            ph.update(pdf=q["pdf"], plan_pages=[q["plan_pdf"]], plan_page_nums=[0])
        else:
            ph["images"] = [{"url": u, "caption": ""} for u in q["img"]]
            if q.get("plan_pdf"):
                ph.update(plan_pages=[q["plan_pdf"]], plan_page_nums=[0])
        ph.update(credit="写真：" + CREDIT[q["src"]] + "の掲載", credit_url=p.get("pdf") or p["url"], geo_q=geo)
        phs["props"][p["id"]] = ph
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ehime/kochi", len(P))


if __name__ == "__main__":
    main()
