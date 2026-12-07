"""data/raw/nagano.json（楽園信州空き家バンクの「古民家風」）から、選んだ古民家を data/properties.json と data/photo_sources.json に足す。

選ぶ基準と見立ては下の PICK に手で書いている。掲載が終わった物件（raw にない）は自動で外れる。
  python3 scripts/add_nagano.py
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "nagano.json"
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
CHECKED = "2026-12-07"

# id: (市町村, 大字など表示名, 地理院の検索語, 上書き項目)
PICK = {
 "419677": ("栄村", "堺（小赤沢）", "長野県下水内郡栄村大字堺", dict(cond=3, ease=2, setting="village", setting_note="秋山郷の小赤沢集落。日本有数の豪雪地",
   features=["10部屋ある大きな2階建て", "敷地約190坪"], utilities="トイレは汲み取り", hazard="資料に記載なし。地図で確認",
   eye="昭和8年の2階建てで230㎡、10部屋。秋山郷の奥、冬は家が雪に埋もれる土地なので、屋根と雪下ろしの段取りが暮らしの中心になる。その覚悟がある人には、50万円でこの大きさの骨組みが手に入る。", ease_note="雪国の大きな家。屋根と水回りから")),
 "434505": ("南木曽町", "吾妻", "長野県木曽郡南木曽町吾妻", dict(cond=3, ease=2, setting="town", setting_note="妻籠宿のある吾妻地区、裏に山",
   features=["延床382㎡の大きな2階建て", "裏山も一緒に売却希望"], cond_note="柱の一部にシロアリの食害跡、雨漏り跡が複数", utilities="下水は枡まで。現状は汲み取り",
   hazard="土砂災害警戒区域内（南木曽町ハザードマップで確認）", law="現地へは町職員の同行なしで行かないこと（町の案内）",
   eye="昭和11年、延床382㎡。木曽谷の家らしく奥に長い。シロアリと雨漏りの跡があるので、買う前に業者の診断を入れてどこまで食われているかを見ること。そこさえ見えれば、50万円は骨組みの値段として破格。", ease_note="シロアリの範囲次第")),
 "428258": ("南木曽町", "吾妻", "長野県木曽郡南木曽町吾妻", dict(cond=3, ease=2, setting="town", setting_note="吾妻地区、敷地裏手の山も敷地に含む",
   features=["明治39年築", "9DKの2階建て"], cond_note="屋根が破損し2階に雨漏り跡。いまはブルーシートで養生", utilities="下水は枡まで設置済み・未接続。現状は汲み取り",
   hazard="土砂災害特別警戒区域（レッド）に隣接", law="移住して住む人の案内が優先（所有者の意向）",
   eye="明治39年、築120年。屋根が破れてブルーシートがかかっている。雨が入り続けると柱と梁が毎年傷むので、買うなら最初の予算は全部屋根へ。逆に言えば、屋根さえ直せば木曽の明治の家が70万円から始められる。", ease_note="屋根が先決")),
 "418012": ("南木曽町", "吾妻（蘭）", "長野県木曽郡南木曽町吾妻", dict(cond=0, ease=3, setting="village", setting_note="旧中山道の蘭（あららぎ）集落",
   features=["昭和5年築", "公共下水道"], utilities="公共下水道", hazard="土砂災害警戒区域内（南木曽町ハザードマップで確認）",
   eye="昭和5年、蘭（あららぎ）の集落の2階建て。妻籠と馬籠のあいだ、旧中山道の山あいで、檜笠づくりで知られた土地。敷地は約49坪と小さいが、下水が来ているので水回りの計画は立てやすい。", ease_note="下水あり。状態は内覧で")),
 "459119": ("南木曽町", "吾妻", "長野県木曽郡南木曽町吾妻", dict(cond=1, ease=4, setting="town", setting_note="吾妻地区",
   features=["明治39年築の平屋", "公共下水道"], cond_note="灯油の給湯器が故障、取り替えが必要", utilities="公共下水道",
   hazard="土砂災害警戒区域内（南木曽町ハザードマップで確認）", law="移住して住む人の案内が優先（所有者の意向）",
   eye="明治39年の平屋で66㎡。小さいぶん、手を入れる範囲が読みやすい。書かれている不具合は給湯器だけ。古民家を一人か二人で始めたい人の、最初の一軒にちょうどいい大きさ。", ease_note="小さな平屋、不具合は給湯器")),
 "459852": ("長野市", "中条日下野", "長野県長野市中条日下野", dict(cond=0, ease=2, setting="woods", setting_note="中条の山あい、大型車は入れない道",
   features=["昭和13年築、延床274㎡", "山林・農地・原野2万㎡余りも取得可"], land_note="宅地661㎡＋山林244㎡。ほかに山林・農地・原野が21,000㎡余",
   hazard="土砂災害警戒区域（地すべり・イエロー）", access="大型車は進入できない",
   eye="昭和13年、延床274㎡の大きな家に、山と畑が2万㎡ついてくる。暮らしごと山に移したい人向け。工事車両が入れない道なので、改修の段取りと費用は小さなトラック前提で考えること。", ease_note="道が細く工事に工夫がいる")),
 "459513": ("長野市", "入山", "長野県長野市大字入山", dict(cond=0, ease=3, setting="village", setting_note="入山の集落",
   features=["明治40年築の平屋", "前の道に下水（農集排）が来ている"], land_note="宅地553㎡＋原野148㎡", utilities="現状は汲み取り。前面道路に下水道（農業集落排水）あり",
   hazard="土砂災害警戒区域（急傾斜地・地すべり・イエロー）",
   eye="明治40年の平屋、9部屋。平屋の古民家は構造が素直で、間取りを変えやすい。下水が前の道まで来ているので、水洗化の見積もりが読みやすいのも助かる。", ease_note="平屋で下水が近い")),
 "443456": ("長野市", "信州新町竹房", "長野県長野市信州新町竹房", dict(cond=3, ease=2, setting="field", setting_note="信州新町の山里。都市計画区域外",
   features=["明治23年築、延床365㎡", "敷地約826坪、農地付き"], cond_note="屋根など大幅な改修が必要", land_note="宅地926㎡、農地1,203㎡、雑種地601㎡",
   law="都市計画区域外。畑の取得には農業委員会の許可", hazard="資料に記載なし。地図で確認",
   eye="明治23年、延床365㎡。この規模の農家が380万円で出るのは、屋根に大きな手が要るから。屋根を直す予算を組めるなら、中の梁組みは長野の山の家らしく太いはず。宿や工房にできる大きさ。", ease_note="屋根の大改修が前提")),
 "441806": ("長野市", "中条日下野", "長野県長野市中条日下野", dict(cond=3, ease=2, setting="village", setting_note="中条の集落",
   features=["延床208㎡の2階建て"], cond_note="基礎の傷みで傾きがある（特に北側）", utilities="簡易水洗",
   hazard="土砂災害警戒区域（急傾斜地・土石流・イエロー）",
   eye="築年は書かれていないが、8部屋の大きな2階建て。基礎が傷んで北側に傾いている。曳き家や基礎の打ち直しをする前提で、骨組みの状態を建築士と見てから決める家。", ease_note="傾きの補修が要る")),
 "421648": ("長野市", "信更町今泉", "長野県長野市信更町今泉", dict(cond=0, ease=3, setting="village", setting_note="信更の山あいの集落",
   features=["延床248㎡、9部屋", "敷地約207坪"], utilities="簡易水洗。水洗化には浄化槽が必要", hazard="資料に記載なし。地図で確認",
   eye="築年不詳の大きな2階建てで、9部屋ある。家財は持ち主が片付けを進めているとあるので、引き渡しの時期は窓口に確認を。浄化槽を入れる費用は最初から見込んでおく。", ease_note="浄化槽の費用を見込む")),
 "437604": ("長野市", "中条御山里", "長野県長野市中条御山里", dict(cond=0, ease=2, setting="field", setting_note="中条の山里、田畑に囲まれる",
   features=["延床233㎡", "隣の田畑2,053㎡も相談可"], utilities="現状は汲み取り", hazard="土砂災害特別警戒区域（急傾斜地・レッド）",
   law="田畑の取得には農地法の許可", eye="築年不詳、9部屋の2階建てに田と畑がつく。ただし急傾斜地のレッドゾーンにかかっていて、建て替えや増築に制限がある。今ある骨組みを直して使い切るつもりで選ぶ家。", ease_note="レッドゾーンで増改築に制限")),
 "454772": ("長野市", "中条御山里", "長野県長野市中条御山里", dict(cond=0, ease=3, setting="village", setting_note="中条の集落",
   features=["平屋で延床173㎡", "60万円"], utilities="現状は汲み取り", hazard="資料に記載なし。地図で確認",
   eye="築年不詳の平屋で173㎡。60万円という値段は、建物を道具として使い倒すための値段。平屋は屋根が大きいぶん、雨漏りの有無を内覧で一番に見ること。", ease_note="平屋。屋根を確認")),
 "439748": ("長野市", "広瀬", "長野県長野市大字広瀬", dict(cond=0, ease=3, setting="village", setting_note="広瀬の集落",
   features=["7DKの2階建て", "公共下水道"], utilities="公共下水道", hazard="土砂災害警戒区域（急傾斜地・地すべり・イエロー、一部レッド）",
   eye="築年不詳の2階建て。下水が来ているので水回りは素直にやれる。区域のレッドが敷地のどこにかかるかで使い方が変わるので、地図で確かめてから見に行くこと。", ease_note="下水あり。区域の位置を確認")),
 "448825": ("長野市", "大岡丙", "長野県長野市大岡丙", dict(cond=0, ease=3, setting="field", setting_note="大岡の山里、北アルプスを望む",
   features=["敷地7,566㎡（田畑・山林つき）", "9部屋"], land_note="宅地578㎡、畑2,005㎡、田1,464㎡、山林2,962㎡、原野557㎡", utilities="個別浄化槽",
   hazard="土砂災害警戒区域（地すべり・イエロー）", law="農地の取得には農業委員会の許可",
   eye="家に田と畑と山が丸ごとついて、合わせて7,500㎡。浄化槽が入っているので水回りの心配は小さい。自給の暮らしを本気でやりたい人向けの一式。", ease_note="浄化槽あり")),
 "435118": ("長野市", "篠ノ井山布施", "長野県長野市篠ノ井山布施", dict(cond=0, ease=3, setting="woods", setting_note="篠ノ井の山あい",
   features=["延床259㎡、8LDK", "山林・原野3万㎡余りつき"], land_note="宅地1,228㎡に加え、山林15,441㎡、原野16,068㎡、溜池620㎡", utilities="公共下水道",
   hazard="土砂災害警戒区域（地すべり・イエロー、物置の一部）",
   eye="8LDKの家に、山と原野が3万㎡。市街地から近い山の家で、下水も来ている。山の手入れまで引き受ける気があるかどうかで、この家の値打ちは大きく変わる。", ease_note="下水あり、広い山つき")),
 "439442": ("長野市", "若穂牛島", "長野県長野市若穂牛島", dict(cond=2, ease=3, setting="field", setting_note="千曲川沿いの田園",
   features=["敷地約587坪", "母屋は築年不詳"], cond_note="屋根や風呂などの改修が必要", land_note="宅地1,464㎡、畑476㎡", utilities="公共下水道",
   hazard="千曲川の洪水浸水想定区域（5〜10m未満）", law="市街化調整区域",
   eye="千曲川沿いの平地に建つ築年不詳の母屋。浸水想定が5〜10mと深い場所なので、2階の使い方と家財の置き場を考えて住む家になる。調整区域なので、店や宿への転用は窓口に先に確認を。", ease_note="屋根と風呂を直す")),
 "457215": ("塩尻市", "北小野", "長野県塩尻市大字北小野", dict(cond=0, ease=3, setting="village", setting_note="北小野の集落",
   features=["明治45年（大正元年）築", "近くの畑750㎡つき"], utilities="公共下水道", hazard="資料に記載なし。地図で確認",
   eye="明治の終わりの2階建てに、畑がついて300万円。現況のまま引き渡しなので、直す前提で見ること。下水が来ているので、水回りの計画は立てやすい。", ease_note="現況渡し、下水あり")),
 "452597": ("塩尻市", "北小野", "長野県塩尻市大字北小野", dict(cond=3, ease=2, setting="village", setting_note="北小野の集落。都市計画区域外", roof="茅葺き（金属屋根で覆っている）",
   built="築100年以上（推定）", features=["茅葺きの古民家", "屋根裏に茅の小屋組みが残る"], cond_note="耐震診断の評点0.35。柱に傾きあり。空き家19年で設備は使えない見込み",
   utilities="公共下水道", hazard="ハザードマップ上の指定なし（掲載元の記載）", annex="昭和62年に1階奥と2階を増築",
   eye="推定築100年超の茅葺きを、金属屋根で包んだ家。耐震の評点は0.35で、補強は必須。柱の傾きは建具に三角の細工をして合わせてある。手間はかかるが、茅の小屋組みが残っている家は今ではそう出ない。", ease_note="耐震補強が必須")),
 "416466": ("塩尻市", "洗馬", "長野県塩尻市大字洗馬", dict(cond=3, ease=2, setting="village", setting_note="洗馬の集落。枝垂桜の長興寺・東漸寺が近い",
   features=["畑300㎡つき", "近くに枝垂桜の寺が二つ"], cond_note="奥座敷の床が抜けている、2階の壁に崩れ、外壁に亀裂。雨漏りも想定", utilities="下水枡は設置・負担金支払い済み、引き込み工事が必要",
   hazard="資料に記載なし。地図で確認", eye="床が抜け、壁が崩れ、雨漏りも想定と、正直に書かれた家。そのぶん、見るべき場所ははっきりしている。下水の負担金は払い済みなので、つなぐ工事だけで済む。", ease_note="大きな補修が必要")),
 "454002": ("生坂村", "東広津", "長野県東筑摩郡生坂村大字東広津", dict(cond=0, ease=3, setting="village", setting_note="犀川沿いの山村",
   features=["大正5年築、延床278㎡", "農地1,986㎡つき"], utilities="入居には浄化槽の設置が必要（現状は汲み取り）", hazard="資料に記載なし。地図で確認",
   eye="大正5年、延床278㎡の大きな家に畑がつく。浄化槽の設置が入居の条件なので、その費用を最初に見積もる。広さを活かして、住まいと仕事場を一つ屋根の下に置ける。", ease_note="浄化槽の設置が前提")),
 "431312": ("辰野町", "辰野", "長野県上伊那郡辰野町大字辰野", dict(cond=3, ease=2, setting="village", setting_note="辰野の町に近い集落。伊北ICまで車12分",
   features=["昭和4年築の平屋", "2階建ての蔵（延べ約40㎡）"], annex="蔵（1階・2階とも19.83㎡）", cond_note="大幅な改修が必須（掲載元の記載）",
   utilities="敷地内に公共枡あり。トイレは現状汲み取り", law="町の定住促進空き家改修費等補助金あり", hazard="資料に記載なし。地図で確認",
   eye="昭和4年の平屋に、2階建ての蔵がつく。大幅な改修が必須と書かれているが、町の改修補助が使える。蔵は書斎や小さな店にちょうどいい大きさ。", ease_note="大改修が前提、町の補助あり")),
 "420389": ("箕輪町", "中箕輪", "長野県上伊那郡箕輪町大字中箕輪", dict(cond=0, ease=3, setting="field", setting_note="伊那谷の田園",
   features=["明治15年築", "はなれと土蔵つき"], annex="はなれ、土蔵", utilities="公共下水道", hazard="資料に記載なし。地図で確認",
   eye="明治15年、築140年を超える母屋に、はなれと土蔵がそろう。伊那谷の農家の一式がそのまま残っている。1975年に増築された部分は、改修で外すか残すかを最初に決めるところ。", ease_note="下水あり、増築部の扱いを決める")),
 "435486": ("岡谷市", "川岸西", "長野県岡谷市川岸西", dict(cond=0, ease=2, setting="town", setting_note="天竜川沿いの川岸地区",
   features=["大正8年築、延床241㎡", "母屋・蔵・小屋"], annex="蔵、小屋", utilities="下水道に接続していない", law="心理的瑕疵物件に該当（詳細は窓口へ）",
   hazard="資料に記載なし。地図で確認", eye="大正8年、母屋と蔵と小屋。岡谷の製糸の時代の家だろう。下水につながっておらず、掲載元は解体も相談としている。心理的瑕疵の内容は必ず窓口で聞いてから判断すること。", ease_note="下水なし、事情を確認")),
 "455361": ("千曲市", "戸倉", "長野県千曲市大字戸倉", dict(cond=2, ease=3, setting="town", setting_note="戸倉の町。戸倉上山田温泉が近い",
   features=["明治24年築、延床419㎡", "敷地約751坪、附属の居宅と物置3棟"], annex="居宅、物置3つ。別に畑626㎡", cond_note="雨漏りあり", utilities="公共下水道",
   hazard="資料に記載なし。地図で確認", eye="明治24年、延床419㎡、敷地751坪。屋敷と呼べる規模で、温泉街にも近い。雨漏りがあるので屋根が最初の仕事。宿や店にする計画なら、この大きさは武器になる。", ease_note="雨漏りの修理から")),
 "450771": ("茅野市", "湖東", "長野県茅野市湖東", dict(cond=1, ease=4, setting="field", setting_note="八ヶ岳西麓の湖東、田園",
   features=["明治17年築の平屋", "風呂・洗面・トイレはリフォーム済み"], cond_note="北側の濡れ縁が破損。耐震診断はしていない", law="景観法などの区域。南西側の道路で後退が必要",
   hazard="資料に記載なし。地図で確認", eye="明治17年の平屋で、水回りはもう直してある。古民家で一番お金がかかる場所が済んでいるので、住み始めるまでが早い。八ヶ岳の西側、空の広い田園。", ease_note="水回りリフォーム済み")),
 "432631": ("茅野市", "米沢", "長野県茅野市米沢", dict(cond=1, ease=4, setting="village", setting_note="茅野の米沢地区",
   features=["延床302㎡", "土蔵あり、家庭菜園スペース"], annex="土蔵（敷地西側）", cond_note="屋根、上下水道の引き込み、電気・ガス工事は済み", utilities="公共下水道",
   hazard="資料に記載なし。地図で確認", eye="築年不詳の大きな家で、屋根と配管と電気はもう手が入っている。システムキッチンや断熱材などリフォーム用の資材も残されている。続きを引き継ぐ形で始められる家。", ease_note="屋根・配管・電気は済み")),
 "454643": ("飯山市", "瑞穂", "長野県飯山市大字瑞穂", dict(cond=0, ease=3, setting="village", setting_note="飯山の瑞穂地区、雪の多い里", roof="草葺き（いまは鋼板で覆っている）",
   features=["草葺きの平屋の古民家", "畑1,414㎡つき"], annex="昭和54年に2階建て部分を増築", utilities="公共下水道",
   hazard="土砂災害警戒区域（土石流）", law="農地の取得には農地法の許可",
   eye="もとは草葺きの平屋で、今は鋼板で覆ってある。屋根の中に茅の小屋組みが残っている可能性が高い。玄関側は雪下ろしが要るので、冬の手間も込みで考えること。", ease_note="雪下ろしが要る")),
 "456778": ("飯山市", "照岡", "長野県飯山市大字照岡", dict(cond=0, ease=3, setting="village", setting_note="千曲川沿いの照岡",
   features=["9DK・延床206㎡", "田畑・山林・原野つき"], annex="2階建ての物置（昭和47年）", land_note="ほかに田197㎡、畑350㎡、山林498㎡、原野1,229㎡",
   utilities="公共下水道", hazard="土砂災害警戒区域（土石流）", law="農地の取得には農地法の許可",
   eye="建築年不詳の9部屋。物置まで含めると収納に困らない。所在地の番地は非公開で、移住して住む人だけに案内する方針。", ease_note="下水あり")),
 "441825": ("飯山市", "照岡", "長野県飯山市大字照岡", dict(cond=1, ease=4, setting="village", setting_note="照岡の集落",
   features=["延床260㎡", "修繕してから引き渡し", "除雪機つき"], cond_note="給水の不具合、南12畳の床と畳は所有者が修繕して引き渡し", utilities="公共下水道",
   hazard="資料に記載なし。地図で確認", law="賃貸も可（月3万円）",
   eye="所有者が直してから引き渡すと明記されている、珍しい家。除雪機までついてくる。買うか借りるか選べるので、まず借りて冬を一度越してみるのもいい。", ease_note="修繕してから引き渡し")),
 "431937": ("飯山市", "富倉", "長野県飯山市大字富倉", dict(cond=1, ease=3, setting="woods", setting_note="富倉の山里",
   features=["2階建ての土蔵造の倉庫", "原野・山林1,276㎡を無償で譲渡"], annex="土蔵造2階建ての倉庫", cond_note="多少の補修が必要（入居者負担）", utilities="トイレは水洗と汲み取り",
   hazard="地すべり防止区域", eye="山の上の富倉の家で、土蔵造りの倉庫と山がつく。屋根は自然に雪が落ちる形なので、雪下ろしの手間は少ない。地すべり防止区域なので、造成や大きな増築は窓口に確認を。", ease_note="補修は小さめ")),
 "458076": ("飯綱町", "坂口", "長野県上水内郡飯綱町大字坂口", dict(cond=0, ease=3, setting="field", setting_note="飯綱の田園",
   features=["延床353㎡・12DK", "土蔵と古井戸", "敷地約1,480坪"], annex="土蔵、古井戸（再生可能と業者確認済み）、隣の山林3,539㎡", utilities="公共下水道",
   hazard="資料に記載なし。地図で確認", law="現況有姿・売主の契約不適合責任は免責。自治会の規定を守ることが契約条件",
   eye="12部屋の大きな母屋に、土蔵と生き返らせられる井戸。敷地は1,480坪。地域の決まりを守ることが契約に入っているので、集落の暮らしに入っていく気持ちで選ぶ家。", ease_note="下水あり。現況渡し")),
 "384706": ("伊那市", "高遠町長藤", "長野県伊那市高遠町長藤", dict(cond=1, ease=4, setting="village", setting_note="高遠の長藤。中学校0.3km、医院0.6km",
   features=["2階建ての土蔵", "シャッター付きガレージ（元鉄工所）", "家庭菜園ができる庭"], annex="土蔵（2階建て・延べ39.66㎡）、ガレージ", utilities="公共下水道。トイレは1階と2階",
   law="若い世帯は購入・改修に最大150万円の市の助成あり", hazard="資料に記載なし。地図で確認",
   eye="土蔵と元鉄工所のガレージがつく。作業場がほしい人にはこれ以上ない組み合わせ。学校も医院も1km圏内で、若い世帯なら市の助成が最大150万円出る。", ease_note="下水あり、トイレ2か所")),
 "399005": ("長和町", "和田", "長野県小県郡長和町和田", dict(cond=2, ease=3, setting="town", setting_note="中山道和田宿のある和田地区",
   features=["延床330㎡・10DK"], cond_note="水回りの修繕が必要", utilities="公共下水道", hazard="資料に記載なし。地図で確認",
   eye="中山道の和田宿がある和田の、10部屋の大きな家。直すのは水回りと書かれている。宿場の町並みに近い大きな家なので、民宿や工房の候補になる。", ease_note="水回りを直す")),
 "459705": ("木島平村", "上木島", "長野県下高井郡木島平村大字上木島", dict(cond=0, ease=3, setting="village", setting_note="上木島の山口地区",
   features=["平屋で7DK", "敷地約307坪"], utilities="現状は汲み取り", law="購入は移住定住を希望する人に限る", hazard="資料に記載なし。地図で確認",
   eye="築年不詳の平屋で7部屋、敷地は300坪。木島平は米どころで、冬は雪が深い。移住して住む人に限った売り物なので、暮らす計画を窓口に伝えるところから。", ease_note="平屋")),
 "418106": ("筑北村", "坂北", "長野県東筑摩郡筑北村坂北", dict(cond=0, ease=3, setting="village", setting_note="坂北の集落",
   features=["延床186㎡の2階建て", "道を挟んだ畑も希望すればセット"], utilities="個別浄化槽", hazard="資料に記載なし。地図で確認",
   eye="築年不詳の7部屋で100万円。浄化槽が入っているのは大きい。道の向かいの畑も一緒に移せるので、家庭菜園から始めたい人に。", ease_note="浄化槽あり")),
 "460431": ("長野市", "七二会", "長野県長野市七二会", dict(cond=0, ease=3, setting="village", setting_note="七二会（なにあい）の山あいの集落",
   features=["延床201㎡", "98万円"], hazard="土砂災害警戒区域（地すべり・急傾斜地・イエロー）",
   eye="築年不詳、延床200㎡の家が100万円を切る。犀川を見下ろす七二会の斜面の集落で、眺めはいい。区域が建物にかかるかどうかを地図で確かめてから見に行くこと。", ease_note="状態は内覧で")),
}

# 写真に「只今商談中につき内覧いただけません」と出ている物件は外す（12/7確認）
SKIP = {"443456", "439748"}

ERA = [(1868, "明治", 1867), (1912, "大正", 1911), (1926, "昭和", 1925)]


def built_text(y):
    if not y:
        return "築年不詳"
    for start, name, base in reversed(ERA):
        if y >= start:
            n = y - base
            return f"{name}{'元' if n == 1 else n}年（{y}年）"
    return f"{y}年"


def num(s):
    m = re.search(r"([\d.]+)m", s or "")
    return float(m.group(1)) if m else None


def main():
    raw = {x["id"]: x for x in json.loads(RAW.read_text(encoding="utf-8"))}
    props = [p for p in json.loads(PROPS.read_text(encoding="utf-8")) if p.get("pref") != "長野県"]
    old = {p["id"]: p for p in json.loads(PROPS.read_text(encoding="utf-8")) if p.get("pref") == "長野県"}
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("nagano-")}
    added, gone = 0, []
    for bid, (muni, place, geo_q, ov) in PICK.items():
        x = raw.get(bid)
        if bid in SKIP:
            continue
        if not x:
            gone.append(bid)
            continue
        k, t = x["kv"], x["text"]
        yr = None
        m = re.search(r"(1[89]\d\d|20\d\d)", k.get("築年月") or k.get("完成年月") or k.get("完成年月日") or "")
        if m:
            yr = int(m.group(1))
        price_s = k.get("価格") or k.get("賃料") or ""
        pm = re.search(r"([\d,]+)万円", price_s)
        price = int(pm.group(1).replace(",", "")) if pm else None
        # 窓口
        sj, tj = t.find("\n相談窓口\n"), t.find("\n取引態様\n")
        office = tel = ""
        if sj > 0 and (tj < 0 or sj < tj):
            pre = t[:sj].strip().split("\n")
            tel, mline = pre[-1].strip(), pre[-2].strip()
            org = t[sj + 6:].split("\n")[0].strip()
            office = f"{mline} {org}".strip()
        elif tj > 0:
            rest = t[tj:].split("\n")
            if "手数料" in rest:
                i = rest.index("手数料")
                office, tel = rest[i + 2].strip(), rest[i + 3].strip()
        pid = f"nagano-{bid}"
        p = {
            "id": pid, "muni": muni, "place": place, "lat": old.get(pid, {}).get("lat"), "lng": old.get(pid, {}).get("lng"), "geo_q": geo_q,
            "src": "rakuen", "src_no": f"物件番号{bid}", "deal": "売買" if k.get("価格") else "賃貸", "price": price,
            "price_text": price_s, "built": built_text(yr), "year": yr, "structure": k.get("構造") or "木造", "roof": "",
            "floors": (k.get("総階数") or k.get("総階数（地上）") or "").replace("階", "階建て") if (k.get("総階数") or k.get("総階数（地上）")) else "",
            "floor_area": num(k.get("建物面積")), "land_area": num(k.get("土地面積")), "land_note": "", "rooms": k.get("間取", ""),
            "cond": 0, "cond_note": "", "beams": "", "features": [], "annex": "", "setting": "village", "setting_note": "",
            "hazard": "", "law": "", "utilities": "", "access": (k.get("交通") or "")[:80], "eye": "", "ease": 3, "ease_note": "",
            "url": x["url"], "pref": "長野県", "office": office, "tel": tel, "checked": CHECKED,
        }
        if p["floors"] == "1階建て":
            p["floors"] = "平屋"
        p.update(ov)
        props.append(p)
        imgs = [{"url": u, "caption": ""} for u in x.get("images", [])[:12]]
        if imgs:
            phs["props"][pid] = {"images": imgs, "credit": "写真：楽園信州空き家バンク（長野県・長野県宅地建物取引業協会）の物件ページ", "credit_url": x["url"]}
        added += 1
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("nagano added", added, "gone (掲載終了)", gone)


if __name__ == "__main__":
    main()
