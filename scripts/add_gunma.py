"""群馬県の古民家を properties.json と photo_sources.json に足す。
出典は県の「空き家関連情報」（https://www.pref.gunma.jp/page/5689.html）から辿った市町村の空き家バンクだけ。
data/raw/banks/{nanmoku,g_midori,maebashi,nakanojo,g_ota}.json（collect_banks.py）の文字を写し、見立ては手で書いた。
南牧村の古民家バンクは築年を載せないので「不明（古民家として掲載）」とし、題に「古民家」とある公開中の家だけを選んだ。
  python3 scripts/add_gunma.py
"""
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PREF = "群馬県"
C = "2026-12-11"
NM = "南牧村役場 移住・定住課（南牧村 古民家バンク）"
NIMG = "https://nanmoku.org/img/"


def nanmoku(no, path, **k):
    return dict(id=f"gunma-nanmoku-{no}", muni="南牧村", src="nanmoku", src_no=f"No.{no}", url="https://nanmoku.org/blog/" + path,
                office=NM, tel="0274-87-2011", built="不明（古民家として掲載）", year=None, structure=k.pop("structure", "木造"),
                price=None, roof="", hazard="南牧村はほぼ全域が土砂災害警戒区域（村の注意書き）。地図で確認", law="", **k)


ITEMS = [
 nanmoku("096", "2026/10/23/%e3%80%90no-096%e3%80%91%e3%81%93%e3%82%8c%e3%81%9e%e9%a4%8a%e8%9a%95%e8%be%b2%e5%ae%b6%e3%80%82%e7%9f%b3%e5%9e%a3%e3%81%ae%e9%9b%86%e8%90%bd%e3%81%ab%e5%bb%ba%e3%81%a4%e5%a4%a7%e3%81%8d%e3%81%aa/",
         place="星尾（中庭集落）", geo_q="群馬県甘楽郡南牧村星尾", deal="売却・賃貸どちらでも可", price_text="価格・賃料は掲載なし（役場に問い合わせ）",
         structure="木造3階建", floors="3階建て", floor_area=312.95, land_area=None, land_note="土地と建物の持ち主が別で、対象は建物だけ",
         rooms="1階139.02㎡・2階113.61㎡・3階60.32㎡、2階に離れ", annex="", cond=2,
         cond_note="掲載の状態は「多少の改修が必要」。残置物が非常に多く、2階の数掛けは傷み始めている",
         utilities="電気引込済み、プロパン、灯油の風呂、簡易水道、浄化槽、水洗（洋式）",
         setting="village", setting_note="石垣と養蚕農家が並ぶ星尾の中庭集落。線ヶ滝や風穴が近い",
         access="駐車場なし（以前借りていた近くの土地は今は使えない）",
         features=["養蚕と蒟蒻の農家だった木造3階建て", "延床312.95㎡、2階に離れ", "建物だけ（土地は別の持ち主）"],
         eye="養蚕と蒟蒻の農家として増築を重ねた木造3階建て。延床は300㎡を超える。残置物はかなり多いが、片付ければ1階から3階までアトリエや作業場にできる広さがある。ただし車を停める場所がなく、土地も別の持ち主のもの。買うにせよ借りるにせよ、土地と駐車の話を役場を通して先に固めること。",
         ease=1, ease_note="片付けが大仕事。駐車場なし",
         photos=["2026/10/全体.jpg", "2026/10/建物横-1000x663.jpg", "2026/10/1階階段-1000x663.jpg", "2026/10/2階　渡り廊下-1000x663.jpg"],
         plans=["2026/10/1階-1000x480.png", "2026/10/2階-1000x478.png", "2026/10/3階-1000x489.png"]),
 nanmoku("089", "2026/06/23/%e3%80%90no-089%e3%80%91%e3%81%8a%e9%a2%a8%e5%91%82%e3%81%af%e7%9f%b3%e6%b2%b9%e3%81%a7%e6%b2%b8%e3%81%8b%e3%81%99%e5%9b%b2%e7%82%89%e8%a3%8f%e3%82%82%e4%ba%8c%e9%9a%8e%e3%82%82%e3%81%82%e3%82%8b/",
         place="大日向（日向雨沢）", geo_q="群馬県甘楽郡南牧村大日向", deal="賃貸", price_text="賃料は掲載なし（役場に問い合わせ）",
         floors="2階建て", floor_area=208.22, land_area=None, rooms="1階102.46㎡・2階105.76㎡", annex="ブロック造の倉庫（半分は利用可）、小屋",
         cond=1, cond_note="掲載の状態は「即入居可」。大雨のときは2階の階段から雨が吹き込むことがある",
         utilities="電気引込済み、プロパン、灯油の風呂、簡易水道、浄化槽、洋式トイレ（外に汲み取り）",
         setting="village", setting_note="役場のある大日向の集落。近所にまだ人が暮らしている",
         access="駐車場あり（敷地に2〜3台）",
         features=["養蚕と蒟蒻の作業をしていた2階建ての農家", "囲炉裏の跡が残る", "即入居可の賃貸、駐車2〜3台"],
         eye="空き家になってまだ1年ほどの農家住宅で、2階は養蚕と蒟蒻の作業場だった。囲炉裏の跡が残り、水洗トイレと浄化槽はもう入っている。借りてすぐ住めるので、まず暮らしてみて、南牧の冬と坂の多さを体で確かめてから次を考える、という使い方に向く。",
         ease=3, ease_note="即入居可。賃貸なので改修は持ち主と相談",
         photos=["2026/06/外観③.jpg", "2026/06/外観②-1000x663.jpg", "2026/06/囲炉裏-1-1000x663.jpg", "2026/06/2階フリースペース②-1000x663.jpg", "2026/06/1階和室②-1000x663.jpg"],
         plans=["2026/06/1階-1000x648.png", "2026/06/2階-1000x644.png", "2026/06/倉庫のみ.png"]),
 nanmoku("087", "2026/06/09/%e3%80%90no-087%e3%80%91%e3%81%8a%e9%a2%a8%e5%91%82%e3%81%af%e3%83%af%e3%82%a4%e3%83%ab%e3%83%89%e3%80%82%e9%a2%a8%e9%80%9a%e3%81%97%e3%81%ae%e8%89%af%e3%81%84%e3%81%93%e3%81%98%e3%82%93%e3%81%be/",
         place="六車（上底瀬）", geo_q="群馬県甘楽郡南牧村六車", deal="賃貸", price_text="賃料は掲載なし（役場に問い合わせ）",
         floors="2階建て", floor_area=109.06, land_area=None, rooms="1階65.27㎡・2階43.79㎡（物件ステータス欄は約79.52㎡と記載）", annex="倉庫",
         cond=2, cond_note="掲載の状態は「多少の改修が必要」。2年前まで使われていて水回りは整っている。冬はかなり寒い",
         utilities="電気引込済み、プロパン、ガスの風呂、簡易水道、汲み取り（洋式）",
         setting="village", setting_note="山に囲まれた六車の上底瀬。近所の人が畑に出ている集落",
         access="駐車場なし（家の脇の少し広がった道路に停める）",
         features=["囲炉裏の残るこじんまりした2階建て", "2階はもと蒟蒻の作業場", "改装は自由（自己負担）"],
         eye="南牧の家としては小さく、延床は109㎡。囲炉裏が残り、2階はもと蒟蒻の作業場だった。風通しはよいが、南が石垣の山際で日当たりが悪く、2階の窓は障子一枚のところもある。借りるなら最初の冬の前に、窓と床の断熱だけは手を入れておきたい。改装は自己負担で自由にしてよいと書かれている。",
         ease=2, ease_note="小さく扱いやすい。寒さ対策が要る",
         photos=["2026/06/全体.jpg", "2026/06/囲炉裏-1000x663.jpg", "2026/06/1階和室-1000x663.jpg", "2026/06/2階-1000x663.jpg"],
         plans=["2026/06/１F-1000x633.png", "2026/06/2F-1000x633.png"]),
 nanmoku("084", "2026/04/01/%e3%80%90no-084%e3%80%91%e9%95%b7%e9%87%8e%e7%9c%8c%e3%81%a8%e3%81%ae%e7%9c%8c%e5%a2%83%e3%81%ab%e3%81%82%e3%82%8b%e7%ab%8b%e6%b4%be%e3%81%aa%e5%ba%ad%e4%bb%98%e3%81%8d%e5%8f%a4%e6%b0%91%e5%ae%b6/",
         place="羽沢（馬坂）", geo_q="群馬県甘楽郡南牧村羽沢", deal="売買", price_text="価格は掲載なし（役場に問い合わせ）",
         floors="2.5階建て（3階は補修途中）", floor_area=243.25, land_area=None, rooms="1階91.22㎡・2階79.32㎡・3階72.71㎡", annex="庭園、敷地内に墓（現状のまま引き渡し）",
         cond=1, cond_note="掲載の状態は「即入居可」。長く別荘として使われ、水回りはきれい。3階は補修途中",
         utilities="電気引込済み、プロパン、ガスの風呂、水道（長野県佐久市臼田支所の管轄）、汲み取り（洋式）。携帯の電波はほぼ入らない",
         setting="woods", setting_note="村のいちばん奥、長野県との県境に近い馬坂。下ると川に出る",
         access="駐車場1台",
         features=["長く別荘だった2.5階建ての古民家", "庭園と川へ下る敷地", "水道は長野県佐久市の管轄"],
         eye="長野との県境に近い馬坂の古民家で、長く別荘として使われてきた。水回りはきれいで、2階は部屋をぐるりと数掛けが囲む。庭園から階段を下ると川に出る。携帯はほぼつながらないので、ケーブルのインターネット工事（約4万円）を最初の出費に数えておくこと。敷地には墓があり、残置物も含めて現状のまま引き渡される。",
         ease=3, ease_note="即入居可。通信の工事は要る",
         photos=["2026/02/全体.jpg", "2026/02/freecompress-庭-450x299.jpg", "2026/02/土間-450x299.jpg", "2026/02/数かけ-450x299.jpg", "2026/02/2階-450x299.jpg"],
         plans=["2026/02/馬坂－間取り図1-1000x602.jpg", "2026/02/馬坂－間取り図2-1000x603.jpg", "2026/02/馬坂－間取り図3-1000x603.jpg"]),
 nanmoku("081", "2025/07/23/81/",
         place="星尾", geo_q="群馬県甘楽郡南牧村星尾", deal="賃貸", price_text="賃料は掲載なし（役場に問い合わせ）",
         floors="2階建て", floor_area=165.99, land_area=None, rooms="1階97.94㎡・2階68.05㎡", annex="畑（隣家に貸出中で原則使えない）",
         cond=2, cond_note="掲載の状態は「多少の補修が必要」。風呂のボイラーは動作未確認",
         utilities="電気引込済み、灯油釜の風呂（動作未確認）、簡易水道、汲み取り（和式）",
         setting="village", setting_note="家が密集する星尾の集落。今も住んでいる家が多い",
         access="駐車場なし（徒歩2分ほど下の道路脇に停める）",
         features=["2階に養蚕と蒟蒻の作業跡", "庭園風に仕立てた浴室", "週末の二拠点向き"],
         eye="2階の奥に養蚕と蒟蒻の作業の跡がそのまま残る家。前の持ち主が浴室を庭園風に仕立てていて、片側を水が川のように流れる。車は徒歩2分下の道路脇に置くことになり、トイレは汲み取り。水洗にするなら浄化槽の工事がいるが、村に住民票を移せば槽本体の設置は村が負担する。",
         ease=2, ease_note="駐車と汲み取りが課題",
         photos=["2025/07/全体.jpg", "2025/07/DSC07971-450x299.jpg", "2025/07/DSC08017-450x299.jpg"],
         plans=["2025/07/１階-450x299.png", "2025/07/２階-450x297.png"]),
 nanmoku("026", "2018/08/31/housebank026/",
         place="大塩沢（小塩沢）", geo_q="群馬県甘楽郡南牧村大塩沢", deal="賃貸", price_text="賃料は掲載なし（役場に問い合わせ）",
         floors="2階建て（使えるのは1階だけ）", floor_area=172, land_area=None, rooms="1階：居間（和室3室）・台所・風呂・トイレ、2階：物置", annex="",
         cond=3, cond_note="建物の左手が損傷（扉が外れている）。掲載から10年以上たち、写真より傷みが進んでいる（掲載の記載）",
         utilities="電気引込済み、プロパン、薪の風呂、簡易水道、汲み取り（和式）",
         setting="village", setting_note="大塩沢の小塩沢地区",
         access="駐車場あり（隣家と調整）",
         features=["赤い屋根の2階建て", "薪で沸かす風呂", "調査は2014年、傷みは進んでいる"],
         eye="「小塩沢の赤い古民家」として載っている家。調査は2014年で、掲載から10年以上たち、写真より傷みが進んでいると村自身が書いている。使えるのは1階だけで、風呂は薪。写真で決めず、必ず現地で建物の左手の損傷と屋根を見てから考えること。",
         ease=1, ease_note="傷みが進行。現地確認が前提",
         photos=["2014/10/026.jpg"], plans=[], maybe=["2014/10/No.026.jpg", "2014/10/26.jpg"]),
 nanmoku("041", "2016/07/19/housebank041/",
         place="大塩沢（大久保）", geo_q="群馬県甘楽郡南牧村大塩沢", deal="売却", price_text="価格は掲載なし（役場に問い合わせ）",
         floors="2階建て", floor_area=162.8, land_area=None, rooms="1階108.26㎡・2階54.54㎡", annex="農地（貸付可）",
         cond=3, cond_note="掲載の状態は「大幅な補修が必要」。畳はすべて撤去され、荒床が踏み抜けている所がある。掲載から10年ほどたち傷みは進んでいる",
         utilities="電気引込済み、プロパン、灯油の風呂（使えるか不明）、汲み取り（和式）。南西の角部屋に湧く井戸",
         setting="village", setting_note="大塩沢の大久保",
         access="駐車場2台",
         features=["しっかりした構造と紹介された古民家", "家の中に今も湧く井戸", "農地も借りられる"],
         eye="構造はしっかりしていると紹介された2階建て。畳はすべて外され、荒床のままで、踏み抜けている所もある。南西の角部屋に昔の井戸が残り、いまも水が湧く。床を張り直し、水回りを入れ直すところから始める家で、そのぶん間取りは自分で決められる。",
         ease=1, ease_note="床と水回りからの大改修",
         photos=["2016/07/041.jpg", "2016/07/P7050054-1000x750.jpg"], plans=[], maybe=["2016/07/bbc97aba2abb0f39d55eeebbdd202df2-1000x963.jpg", "2016/07/cf05fbb43e4faeb492729dd8d2b16b44-1000x963.jpg"]),
 dict(id="gunma-midori-8-7", muni="みどり市", place="笠懸町西鹿田", geo_q="群馬県みどり市笠懸町西鹿田1365", src="g_midori", src_no="物件8-7",
      url="https://www.city.midori.gunma.jp/kankyo/1001623/1001722/1005000/1005962.html",
      pdf="https://www.city.midori.gunma.jp/_res/projects/default_project/_page_/001/005/962/akiya8-7.pdf",
      plan_pages=["https://www.city.midori.gunma.jp/_res/projects/default_project/_page_/001/005/962/akiya8-7.pdf"],
      office="有限会社シカダ設備（みどり市空き家バンクの問合せ先）", tel="0277-32-3152", deal="売却", price=700, price_text="700万円",
      built="大正11年", year=1922, structure="木造瓦葺平家建", roof="瓦葺", floors="平屋", floor_area=108.79, land_area=828.0, rooms="5DK",
      annex="物置2棟（33.05㎡・14.87㎡）、車庫29.16㎡、畑1664㎡（2筆）", cond=0, cond_note="資料で確認（写真では外壁と庭が荒れている）", utilities="資料で確認", setting="field",
      setting_note="みどり市笠懸町、桐生の西の平地", access="上毛電鉄 新川駅 約2.4km、JR両毛線 岩宿駅 約4km。駐車場あり", hazard="資料に記載なし。地図で確認", law="非線引都市計画区域、用途地域なし（建ぺい率70％・容積率400％）",
      land_note="畑1664㎡（2筆）は農地法の手続きが要ることがある",
      features=["大正11年の瓦葺の平屋", "敷地828㎡、畑1664㎡と物置・車庫つき", "700万円"],
      eye="大正11年、築100年を越えた瓦葺の平屋。敷地は828㎡あり、物置と車庫、畑がつく。平屋の5DKは間仕切りを抜けば広い一間にしやすく、天井を外して小屋組を見せる改修に向く。設備の状態は資料にないので、見学で水回りと屋根の傷みを確かめること。",
      ease=2, ease_note="平屋で手を入れやすい。設備は現地で確認"),
 dict(id="gunma-maebashi-r8-4", muni="前橋市", place="岩神町三丁目", geo_q="群馬県前橋市岩神町3丁目", src="maebashi", src_no="登録番号R8-4",
      url="https://www.city.maebashi.gunma.jp/material/files/group/63/R8-4_2.pdf",
      pdf="https://www.city.maebashi.gunma.jp/material/files/group/63/R8-4_2.pdf",
      office="株式会社アートタウン（前橋市空き家バンクの協力事業者）", tel="027-288-0122", deal="売却", price=1800, price_text="1,800万円",
      built="昭和8年1月", year=1933, structure="木造", roof="", floors="平屋", floor_area=82.64, land_area=409.56, rooms="4DK（和室・台所・風呂・トイレ）",
      annex="駐車場2台", cond=0, cond_note="資料で確認（建築確認なし、耐震の区分は未記入）",
      utilities="電気引込済み、都市ガス、ガスの風呂、上水道、下水道、水洗（和式・洋式）", setting="town",
      setting_note="前橋の市街地、利根川に近い岩神町", access="上毛電鉄 中央前橋駅 徒歩約38分（約3.0km）",
      hazard="資料に記載なし。利根川に近いので浸水を地図で確認", law="市街化区域（第一種住居地域）",
      features=["昭和8年の木造平屋", "土地409.56㎡、駐車2台", "都市ガス・上下水道の市街地"],
      eye="昭和8年の木造平屋が、前橋の市街地で土地124坪つき。都市ガスと上下水道が来ていて、古民家としては暮らしの土台が整っている。平屋82㎡なので、耐震補強と断熱をまとめてやっても規模は大きくない。価格は土地の値段が大半と見て、建物を活かすか判断すること。",
      ease=3, ease_note="市街地で設備が整う"),
 dict(id="gunma-nakanojo-563", muni="中之条町", place="大字中之条町", geo_q="群馬県吾妻郡中之条町大字中之条町", src="nakanojo", src_no="No.563",
      url="https://www.town.nakanojo.gunma.jp/uploaded/attachment/5902.pdf",
      pdf="https://www.town.nakanojo.gunma.jp/uploaded/attachment/5902.pdf",
      office="ＭＦプラン（中之条町 空家バンクの問合せ先）", tel="0279-25-7655", deal="売買", price=1500, price_text="1,500万円",
      built="昭和23年", year=1948, structure="木造／亜鉛メッキ鋼板葺／平家建", roof="亜鉛メッキ鋼板葺", floors="平屋", floor_area=91.76, land_area=544.74,
      rooms="5SDK", annex="蔵、車庫、温室、鳥かご、井戸、庭", cond=0, cond_note="建物内に残置物あり、現況有姿での引き渡し（資料の記載）",
      utilities="電気引込済み、プロパン、灯油の風呂、上水道、公共下水、水洗（洋式）", setting="town",
      setting_note="中之条の町なか。スーパーまで約200m", access="JR吾妻線 中之条駅 約850m（徒歩約13分）",
      hazard="資料に記載なし。地図で確認", law="",
      features=["昭和23年の平家建て古民家", "蔵・車庫・温室・井戸つき", "中之条駅から徒歩13分"],
      eye="町なかに建つ、広い庭のある昭和23年の平屋。蔵と井戸、温室まで残っている。持ち主は「縁側での月見も素敵」と話しているそうで、庭と縁側をどう残すかがこの家の改修の芯になる。駅まで歩けて、上下水道も来ている。残置物は入居時期と合わせて相談。",
      ease=3, ease_note="町なかで設備が整う"),
 dict(id="gunma-ota-r7-35", muni="太田市", place="市場町", geo_q="群馬県太田市市場町", src="g_ota", src_no="登録番号R7-35",
      url="https://www.city.ota.gunma.jp/uploaded/attachment/37408.pdf",
      pdf="https://www.city.ota.gunma.jp/uploaded/attachment/37408.pdf",
      office="株式会社 秀和住研（太田市空き家バンクの担当業者）", tel="0276-30-4117", deal="建物・土地売却", price=300, price_text="300万円",
      built="昭和21年", year=1946, structure="木造瓦葺平屋", roof="瓦葺", floors="平屋", floor_area=95.42, land_area=884.8,
      rooms="", annex="地目は宅地・畑・山林", cond=0, cond_note="資料で確認",
      utilities="電気引込み済み、上水道、プロパン、汲み取り", setting="village",
      setting_note="太田市北部の市場町、毛里田の田園", access="東武桐生線 野州山辺駅 2.3km",
      hazard="資料に記載なし。地図で確認", law="市街化区域（第一種住居地域、建ぺい率60％・容積率200％）",
      land_note="地目に畑と山林を含む（畑は農地法の手続きが要ることがある）",
      features=["昭和21年の瓦葺の平屋", "土地884.80㎡（267坪）", "300万円"],
      eye="終戦の翌年、昭和21年に建った瓦葺の平屋が、267坪の土地つきで300万円。トイレは汲み取りなので、下水が来ているかを確かめて水洗にするのが最初の工事になる。土地が広いぶん、畑や離れを足して暮らしを組み立てられる。",
      ease=2, ease_note="水回りから。土地は広い"),
]
CREDIT = {"nanmoku": "写真：南牧村 古民家バンク（南牧山村ぐらし支援協議会）の物件ページ", "g_midori": "写真：みどり市空き家バンクの物件資料",
          "maebashi": "写真：前橋市空き家バンクの登録カード", "nakanojo": "写真：中之条町 空家バンクの物件資料", "g_ota": "写真：太田市空き家バンクの物件資料"}


def check(p):
    """元資料の文字に、載せる数字が入っているかを確かめる。"""
    name = p["src"]
    d = json.loads((RAW / f"{name}.json").read_text(encoding="utf-8"))
    rec = next(x for x in d["details"] if urllib.parse.unquote(x["url"]).rstrip("/") == urllib.parse.unquote(p["url"]).rstrip("/"))
    body = rec["body"].replace("\n", "").replace(" ", "")
    z = lambda s: s.translate(str.maketrans("０１２３４５６７８９．，", "0123456789.,"))
    bz = z(body)
    if p["floor_area"]:
        fa = f'{p["floor_area"]:.2f}'.rstrip("0").rstrip(".")
        assert fa in bz, (p["id"], "floor", fa)
    if p.get("land_area"):
        assert f'{p["land_area"]:.2f}'.rstrip("0").rstrip(".") in bz.replace(",", ""), (p["id"], "land")
    if p.get("price"):
        assert f'{p["price"]:,}' in bz or str(p["price"]) in bz or f'{p["price"] * 10000:,}' in bz, (p["id"], "price")
    if p.get("year"):
        assert z(p["built"]).replace("年1月", "年").replace(" ", "")[:4] in bz, (p["id"], "built")
    no = p["src_no"].split("No.")[-1].replace("登録番号", "").replace("物件", "")
    assert no in bz or no in rec.get("text", "") or no in rec["url"], (p["id"], "no")  # 前橋は番号が掲載ページのリンク名だけにある


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("gunma-")}
    for it in ITEMS:
        it = dict(it)
        photos, plans, maybe = it.pop("photos", []), it.pop("plans", []), it.pop("maybe", [])
        pdf, plan_pages = it.pop("pdf", None), it.pop("plan_pages", None)
        p = {"beams": "", "land_note": "", "access": "", "rooms": "", "annex": "", "pref": PREF, "checked": C, **it}
        check(p)
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if photos:
            ims = [{"url": NIMG + urllib.parse.quote(u), "caption": ""} for u in photos]
            ims += [{"url": NIMG + urllib.parse.quote(u), "caption": "", "check": True} for u in maybe]
            ims += [{"url": NIMG + urllib.parse.quote(u), "caption": f"間取り図{i}", "plan": True} for i, u in enumerate(plans, 1)]
            phs["props"][p["id"]] = {"images": ims, "credit": CREDIT[p["src"]], "credit_url": p["url"], "geo_q": p["geo_q"]}
        elif pdf:
            phs["props"][p["id"]] = {"pdf": pdf, "credit": CREDIT[p["src"]], "credit_url": p["url"], "geo_q": p["geo_q"]}
            if plan_pages:
                phs["props"][p["id"]]["plan_pages"] = plan_pages
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("gunma", len(ITEMS))


if __name__ == "__main__":
    main()
