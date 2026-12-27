"""長崎県・熊本県の古民家を足す（12/27 の毎日2県）。
熊本：県の「熊本県空き家バンクプラットフォーム」kumamoto-akiya360.jp（km360、県内の市町村バンクを集めた県のサイト。熊本市・荒尾・阿蘇・天草は載っていない）。
  間取り図を出している戦前の家だけを選んだ。交渉中・賃貸契約中の物件は外した。
長崎：県のまとめ（nagasaki-iju.jp）が開けないので市のバンクを直接。五島市「五島の島ぐらし」（ng_goto）、壱岐市「いきしまぐらし」（ng_iki）。
  長崎市のバンクは戦前の家が1件（1949年、片淵）だけで、写真の取り込みを見送った。
値は data/raw/banks/*.json の本文から手で写し、check() で確かめる。写真は data/raw/preview/*.txt の順。
  python3 scripts/add_nagasaki_kumamoto.py
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
RAW = ROOT / "data" / "raw" / "banks"
PRE = ROOT / "data" / "raw" / "preview"
C = "2026-12-27"
Z = lambda s: unicodedata.normalize("NFKC", s)

NG = dict(office="空き家バンク相談室（NPO法人五島空き家マッチング研究所）", tel="0959-74-3292")
NAGOMI = "和水町空き家バンク（なごみ移住計画）。利用登録をしてから内覧"
NAN = "南関町空き家バンク"


def K(key, muni, gun, place, price, built, year, fa, la, rooms, util, cond, cnote, annex, access, hazard, land_note, setting, snote, feats, eye,
      office, tel="", plan=(0,), deal="売買", price_text=None):
    pid = "kumamoto-" + {"和水町": "nagomi", "玉名市": "tamana", "八代市": "yatsushiro", "山鹿市": "yamaga", "美里町": "misato", "南関町": "nankan"}[muni] + "-" + key
    return dict(id=pid, src="km360", key="p1%09d" % int(key), pref="熊本県", muni=muni, gun=gun, place=place, deal=deal, price=price,
                price_text=price_text or (f"{price}万円" if price else ""), built=built, year=year, fa=fa, la=la, rooms=rooms, util=util,
                cond=cond, cnote=cnote, annex=annex, access=access, hazard=hazard, land_note=land_note, setting=setting, snote=snote,
                feats=feats, eye=eye, office=office, tel=tel, plan=plan, structure="木造", no="",
                must=[str(fa), str(la)] + ([f"{price}万円"] if price else []))


P = [
 K("947", "和水町", "玉名郡", "焼米", 220, "1938年（昭和13年）", 1938, 180.99, 420.15, "4LDK", "簡易水道、簡易水洗（洋式）、プロパンガス", 3,
   "廊下・縁側・2階の床に沈みがあり、大規模な修繕が要る。過去に床上浸水あり（掲載による）", "駐車2台程度", "焼米バス停まで0.7km、新玉名駅まで11.6km",
   "洪水浸水想定区域（0.5〜3.0m未満）", "建物の測量と更正登記が必要（掲載による）。現状引き渡し", "village", "和水町焼米。菊池川流域の集落",
   ["昭和13年の2階建て", "広い土間と2階の大空間", "220万円"], "昭和13年の2階建てで、玄関の土間が広く、2階はひと続きの大きな部屋になっている。直す所は多く、過去に床上浸水もあった。そこを承知で、大きな箱を自分で作り直したい人向け。", NAGOMI),
 K("871", "和水町", "玉名郡", "高野", 250, "1927年（昭和2年、平成4年に2階増築）", 1927, 192.04, 859.36, "5K以上", "簡易水道、汲み取り（洋式）、プロパンガス", 3,
   "1階の天井・床・壁と水回り全般に修繕が要る。ガス給湯器は水漏れ（掲載による）", "軽量鉄骨造の倉庫1棟", "高野バス停まで0.4km",
   "資料に記載なし。地図で確認", "家財は処分済み。現状引き渡し", "village", "和水町高野。敷地859㎡",
   ["昭和2年の家", "敷地859㎡", "家財は片付け済み"], "昭和2年の家に、平成4年に2階を足してある。2階は比較的きれいで、手を入れるのは1階と水回り。家財は片付いていて、敷地は859㎡ある。", NAGOMI),
 K("1197", "和水町", "玉名郡", "中十町", 800, "1916年（大正5年）", 1916, 183.64, 888.67, "5K以上", "井戸（ボーリング）、汲み取り（洋式）、プロパンガス", 2,
   "補修が要る（掲載による）", "駐車2台程度", "資料に記載なし", "資料に記載なし。地図で確認", "所有者と直接交渉する物件。現状引き渡し", "village", "和水町中十町",
   ["大正5年の家", "敷地888㎡", "続き間の多い平面"], "大正5年の家で、敷地は888㎡。部屋が横に長く続く、昔の農家らしい平面。所有者と直接話して決める物件なので、条件はじっくり詰められる。", NAGOMI),
 K("323", "和水町", "玉名郡", "上板楠", 100, "1935年（昭和10年）", 1935, 177.54, 572.49, "5K以上", "地域の共同井戸、浄化槽（し尿のみ）・水洗（洋式）、プロパンガス、灯油ボイラー", 3,
   "雨漏りあり。大規模な補修が要る（掲載による）", "駐車場あり", "三加和支所入口バス停まで2.2km", "資料に記載なし。地図で確認", "所有者と直接交渉する物件。現状引き渡し", "village", "和水町上板楠。三加和の山あい",
   ["昭和10年の2階建て", "土間と8帖の続き間", "100万円"], "昭和10年の2階建てが100万円。土間と8帖の続き間が残る。雨漏りがあり、手は大きくかかる。それでも骨組みを生かして直したい人に。", NAGOMI),
 K("984", "和水町", "玉名郡", "瀬川", 280, "1927年（昭和2年）", 1927, 140.82, 630.54, "5K以上", "井戸（ボーリング）、汲み取り（和式）、プロパンガス、電気温水器", 3,
   "1階北側の物置の天井に雨漏り、北側和室の床に沈みがある（掲載による）", "駐車3台程度", "白石バス停まで0.4km、新玉名駅まで3.6km",
   "土砂災害警戒区域（急傾斜地の崩壊）", "白アリ防蟻処理を勧める（掲載による）。現状引き渡し", "village", "和水町瀬川。新玉名駅まで3.6km",
   ["昭和2年の家", "広縁と6帖の続き間", "新幹線駅に近い"], "昭和2年の家で、広縁に面して6帖の部屋が並ぶ。新玉名駅まで3.6kmと、山あいの古い家にしては出やすい。雨漏りと床の沈みは直す前提。", NAGOMI),
 K("1167", "玉名市", "", "高瀬", 300, "不明（築150年以上の古民家と掲載）", None, 167.25, 200.33, "4DK", "上水道、下水道、水洗トイレ（和式に洋式便座）、灯油の風呂", 2,
   "補修が要る（掲載による）", "駐車場なし（近くに有料駐車場）", "JR玉名駅まで1.9km、新玉名駅まで1.7km", "資料に記載なし。地図で確認", "仲介はアルバ不動産（掲載による）", "town", "玉名市高瀬。高瀬裏川の町なか",
   ["築150年以上の町家", "高瀬裏川のそば", "カフェにも向く"], "築150年を超える古民家で、高瀬裏川に近い町なかにある。住むのはもちろん、カフェにしても面白い造り。車は近くの有料駐車場を借りる。", "玉名市空き家バンク（仲介：アルバ不動産）"),
 K("160", "八代市", "", "鏡町鏡村", None, "1945年（昭和20年）", 1945, 86.81, 213.19, "5K以上", "公営水道、下水、電気の風呂、洋式トイレ", 2,
   "掲載に補修の記載なし。内覧で確かめること", "駐車場あり", "八代農業高校前バス停から100m", "資料に記載なし。地図で確認", "賃貸。仲介はにしざき不動産（掲載による）", "town", "八代市鏡町",
   ["昭和20年の2階建て", "月6万円で借りられる", "バス停まで100m"], "昭和20年の2階建てを月6万円で借りられる。部屋数が多く、2階にも3部屋ある。バス停まで100m。", "八代市空き家バンク（仲介：にしざき不動産）", tel="0965-32-6003", plan=(1,), deal="賃貸", price_text="月6万円（賃貸）"),
 K("902", "和水町", "玉名郡", "用木", 80, "1948年（昭和23年、平成14年に浴室・縁側改修と2階増築）", 1948, 121.95, 625.58, "5K以上", "井戸（ボーリング）、合併浄化槽・水洗（洋式）、プロパンガス、電気温水器", 3,
   "大規模な補修が要る。雨漏りは目視ではなし（掲載による）", "倉庫、車庫、駐車2台程度", "用木農協前バス停まで0.3km", "資料に記載なし。地図で確認", "現状引き渡し", "village", "和水町用木",
   ["昭和23年の家", "80万円", "倉庫と車庫つき"], "昭和23年の家が80万円。浴室と縁側は平成14年に直してあり、トイレは水洗。倉庫と車庫もついて、道具を広げる場所に困らない。", NAGOMI),
 K("1083", "山鹿市", "", "菊鹿町木野", 450, "1947年（昭和22年）", 1947, 171.97, 428.33, "5K以上", "井戸水、浄化槽・水洗（洋式）、プロパンガス、灯油と薪の風呂", 2,
   "補修が要る（掲載による）", "駐車場あり", "資料に記載なし", "資料に記載なし。地図で確認", "不動産仲介業者との契約（掲載による）", "village", "山鹿市菊鹿町木野",
   ["昭和22年の家", "薪で焚ける風呂", "2階に18帖の大部屋"], "昭和22年の家で、風呂は灯油と薪の両方で焚ける。2階には18帖の大部屋がある。空き家になったばかりで、傷みは少なめ。", "山鹿市空き家バンク", plan=(9, 10)),
 K("586", "美里町", "下益城郡", "川越", 80, "1924年（大正13年）", 1924, 79.99, 597.11, "5K以上", "町営水道、汲み取り、プロパンガス、灯油ボイラー", 2,
   "補修が要る。残置物あり（掲載による）", "ガレージ、駐車3台以上", "山奥で車が要る。2025年8月の豪雨で町道が壊れ、迂回路で案内中（掲載による）", "資料に記載なし。地図で確認",
   "私道の通行について近所との覚書を引き継ぐ。元の住人の飼い猫を引き継いでほしいという希望あり（掲載による）", "woods", "美里町川越。山の上の一軒家",
   ["大正13年の家", "山を見渡す眺め", "80万円"], "大正13年の家が山の上に建っていて、庭から山並みが見渡せる。80万円。道は豪雨で壊れて迂回路になっている。猫を一匹、引き継いでほしいそうだ。", "美里町空き家バンク", plan=(1, 2)),
 K("25", "南関町", "玉名郡", "長山", 100, "1931年（昭和6年）", 1931, 158.29, 613.88, "5K以上", "共同井戸、汲み取り（洋式）、プロパンガス", 3,
   "過去に白アリ被害（駆除済み）。大規模な補修が要る（掲載による）", "敷地内に車は入りにくい。近くに月3,000円ほどの駐車場", "庄山バス停まで1.1km", "資料に記載なし。地図で確認", "家財の一部は所有者が処分する予定（掲載による）", "village", "南関町長山",
   ["昭和6年の2階建て", "大きな土間", "100万円"], "昭和6年の2階建てで、真ん中に大きな土間がある。100万円。道が細く車は敷地に入れないので、近くの駐車場を借りる。", NAN, plan=(0, 1)),
 K("1047", "南関町", "玉名郡", "下坂下", 100, "1935年（昭和10年）", 1935, 119.82, 502.78, "", "井戸、水洗（洋式）、プロパンガス", 3,
   "柱や梁の一部に傾きや歪みがある（掲載による）", "駐車場あり", "資料に記載なし", "宅地と建物の一部が急傾斜地崩壊危険区域", "畑・田・山林も一緒に売りたい希望（掲載による）", "village", "南関町下坂下",
   ["昭和10年の家", "離れつき", "田畑と山林も買える"], "昭和10年の母屋に離れがつき、田んぼと畑、山林もまとめて買える。柱と梁に傾きがあるので、構造を見られる人と一緒に行くこと。", NAN, plan=(4,)),
 K("868", "南関町", "玉名郡", "関下", 100, "1877年（明治10年）", 1877, 149.57, 633.7, "5K以上", "井戸水、公共下水道、水洗トイレ", 3,
   "建物全体に傾きがあり、床の沈下や雨漏り跡もある。屋根と外壁の手入れ時期（掲載による）", "駐車場あり", "資料に記載なし", "資料に記載なし。地図で確認", "山林も含めて売る（掲載による）", "village", "南関町関下",
   ["明治10年の家", "築148年", "100万円"], "明治10年、築148年の家が100万円。全体に傾きがあり、ジャッキアップや耐震補強がいるかもしれない。それでも明治の家を自分の手で起こしたい人に。", NAN, plan=(1,)),
]

G = dict(pref="長崎県", muni="五島市", gun="", src="ng_goto", structure="木造", **NG)
P += [
 dict(G, id="nagasaki-goto-790", key="10233", place="三井楽町濱ノ畔", no="物件No.790", deal="賃貸", price=None, price_text="月3万2千円（賃貸）", built="1937年（昭和12年）", year=1937,
      fa=122.31, la=634.73, rooms="", util="上水道、水洗（浄化槽）、プロパンガス、灯油の風呂", cond=1, cnote="補修は不要。納戸と外壁はリフォーム済み（掲載による）",
      annex="駐車1台、菜園65㎡", access="小学校まで90m、海まで300m", hazard="資料に記載なし。地図で確認",
      land_note="移住者向け。50歳未満の世帯を希望（掲載による）。仲介はくらす企画（0959-76-3377）", setting="village", snote="五島市三井楽。海まで歩いて2〜3分",
      feats=["昭和12年の古民家", "海まで歩いて2〜3分", "菜園つき"], eye="昭和12年の古民家で、海まで歩いて2〜3分。納戸と外壁は直してあり、すぐ住める。小学校も店も近く、家族で島に移る人に向く。",
      must=["790", "32000円", "昭和12年", "634.73", "122.31", "受付中"], tel="0959-76-3377", office="くらす企画（五島市空き家バンクの仲介）"),
 dict(G, id="nagasaki-goto-744", key="10184", place="三井楽町濱ノ畔", no="物件No.744", deal="賃貸", price=None, price_text="月2万円（賃貸）", built="1949年（昭和24年）頃", year=1949,
      fa=145.2, la=None, rooms="", util="上水道、汲み取り、プロパンガス、灯油の風呂", cond=2, cnote="多少の補修が要る（掲載による）",
      annex="駐車場、農地・菜園", access="小学校まで50m、商店まで5m", hazard="資料に記載なし。地図で確認",
      land_note="ペット可（屋内・屋外）", setting="village", snote="五島市三井楽。小学校の目の前",
      feats=["昭和24年ごろの家", "月2万円", "ペット可・畑つき"], eye="昭和24年ごろの家を月2万円で借りられる。小学校まで50m、店は目の前。ペットも飼えて、畑もある。",
      must=["744", "20000円", "昭和24年", "145.2", "受付中"]),
 dict(G, id="nagasaki-goto-698", key="10126", place="玉之浦町玉之浦", no="物件No.698", deal="賃貸", price=None, price_text="月2万円（賃貸。購入は要相談）", built="1942年（昭和17年）頃", year=1942,
      fa=89.68, la=None, rooms="", util="上水道、汲み取り、プロパンガス", cond=2, cnote="多少の補修が要る（掲載による）",
      annex="駐車1台", access="小浦海水浴場まで約1km、支所まで0.7km", hazard="資料に記載なし。地図で確認",
      land_note="ペット可（屋内・屋外）。購入も相談できる", setting="village", snote="五島市玉之浦。釣りと海の暮らし",
      feats=["昭和17年ごろの家", "海水浴場まで1km", "月2万円、買うのも相談可"], eye="昭和17年ごろの家で、海水浴場まで1km。釣りをしながら暮らしたい人向け。月2万円で借りられて、買うのも相談できる。",
      must=["698", "20000円", "昭和17年", "89.68", "受付中"]),
 dict(G, id="nagasaki-goto-424", key="10013", place="玉之浦町玉之浦", no="物件No.424", deal="売買", price=100, price_text="100万円", built="1934年（昭和9年）頃", year=1934,
      fa=66.11, la=162.82, rooms="", util="上水道、簡易水洗、プロパンガス、電気の風呂", cond=2, cnote="補修が要る。2022年6月にシロアリ消毒済み（5年保証）（掲載による）",
      annex="駐車場なし", access="支所まで0.15km、商店まで0.5km", hazard="資料に記載なし。地図で確認",
      land_note="家具込みで売りたい希望（要相談）。ペット可", setting="village", snote="五島市玉之浦。港に近い集落",
      feats=["昭和9年ごろの家", "100万円", "シロアリ消毒済み"], eye="昭和9年ごろの小さな家が100万円。シロアリ消毒は済んでいて、家具ごと譲りたいという。島の端の静かな集落で、身軽に暮らしを始めたい人に。",
      must=["424", "1000000円", "昭和9年", "162.82", "66.11", "受付中"]),
 dict(pref="長崎県", muni="壱岐市", gun="", src="ng_iki", id="nagasaki-iki-177", key="13045", place="勝本町仲触", no="177", deal="売買", price=300, price_text="300万円",
      built="1932年（昭和7年。昭和27・39・63年に増築）", year=1932, fa=401.49, la=542.75, rooms="", structure="木造瓦葺2階建て",
      util="上水道、合併浄化槽・洋式トイレ、プロパンガス", cond=2, cnote="小規模な改修が要る（掲載による）", annex="1階に車庫（120.14㎡）、倉庫、農地3反ほど",
      access="平川橋バス停まで1km、霞翠小学校まで1km", hazard="資料に記載なし。地図で確認", land_note="建物は未登記。荷物は現状のまま引き渡し、改修費は買主負担（掲載による）",
      setting="village", snote="壱岐市勝本町。島の北の農村", feats=["昭和7年からの母屋", "建築面積401㎡の大きな家", "倉庫と農地3反つき"],
      eye="昭和7年の母屋に、昭和27年、39年、63年と建て増してきた大きな家。倉庫と3反ほどの農地もついて300万円。広い家でDIYを楽しみたい人に。",
      must=["177", "300万円", "昭和7年", "542.75", "401.49"], office="壱岐市地域共創課（空き家・空き地バンク）", tel="0920-48-1134"),
]

CREDIT = {"km360": "熊本県空き家バンクプラットフォーム", "ng_goto": "五島市空き家バンク（五島の島ぐらし）", "ng_iki": "壱岐市空き家・空き地バンク（いきしまぐらし）"}


def raw(bank):
    return json.loads((RAW / f"{bank}.json").read_text(encoding="utf-8"))["details"]


def find(dets, key):
    for r in dets:
        u = r["url"].rstrip("/")
        if u.endswith("/" + key) or u.endswith(f"detail_{key}.html"):
            return r
    raise KeyError(key)


def pre(bank, pkey):
    out = []
    for ln in (PRE / f"{bank}.txt").read_text(encoding="utf-8").splitlines():
        a = ln.split(" ")
        if a[0] == pkey and len(a) >= 5:
            out.append((int(a[1]), (int(a[2].strip("(,")), int(a[3].strip(")"))), a[-1]))
    return out


def check(q, body):
    bz = Z(re.sub(r"\s+", "", body)).replace(",", "")
    for m in q["must"]:
        assert Z(m).replace(",", "").replace(" ", "") in bz, (q["id"], m)
    head = body[:body.find("基本情報")] if "基本情報" in body else body[:600]  # 題名と概要の部分だけ見る（備考の「売買成約時は…」を拾わない）
    assert not re.search("交渉中|商談中|成約|契約中", head), (q["id"], re.search("交渉中|商談中|成約|契約中", head).group())


def images(q, r):
    cap = lambda u, pl: {"url": u, "caption": "間取り図（元の掲載）", "plan": True} if pl else {"url": u, "caption": ""}
    if q["src"] == "km360":
        rows = pre("km360", q["key"])
        photos = [cap(u, False) for i, _, u in rows if i not in q["plan"]][:14]
        return photos + [cap(u, True) for i, _, u in rows if i in q["plan"]]
    if q["src"] == "ng_goto":
        rows = [(i, s, u) for i, s, u in pre("ng_goto", f"detail_{q['key']}_html") if f"/{q['key']}_" in u and u.endswith("_l.jpg")]
        odd = [u for i, s, u in rows if abs(s[0] / s[1] - 4 / 3) > 0.05]
        assert len(odd) == 1, (q["id"], odd)
        return [cap(u, False) for i, s, u in rows if u not in odd][:14] + [cap(odd[0], True)]
    if q["src"] == "ng_iki":
        rows = [u for i, s, u in pre("ng_iki", q["key"]) if "/wp-content/uploads/" in u]
        return [cap(u, False) for u in rows if u.lower().endswith(".jpg")][:14] + [cap(u, True) for u in rows if u.lower().endswith(".png")]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp}
    ids = {q["id"] for q in P}
    props = [p for p in allp if p["id"] not in ids]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    for q in P:
        r = find(raw(q["src"]), q["key"])
        check(q, r["body"])
        geo = q["pref"] + q["gun"] + q["muni"] + q["place"]
        no = q["no"] or r["title"].split("物件詳細 | ")[-1].strip()
        p = {"id": q["id"], "pref": q["pref"], "muni": q["muni"], "place": q["place"], "geo_q": geo, "src": q["src"], "src_no": no,
             "url": r["url"], "office": q["office"], "tel": q["tel"], "deal": q["deal"], "price": q["price"], "price_text": q["price_text"], "built": q["built"],
             "year": q["year"], "structure": q["structure"], "roof": "", "floors": "", "floor_area": q["fa"], "land_area": q["la"], "rooms": q["rooms"],
             "annex": q["annex"], "cond": q["cond"], "cond_note": q["cnote"], "utilities": q["util"], "setting": q["setting"], "setting_note": q["snote"],
             "features": q["feats"], "eye": q["eye"], "ease": {3: 1, 2: 2, 1: 3}[q["cond"]], "ease_note": q["cnote"], "access": q["access"],
             "hazard": q["hazard"], "beams": "", "land_note": q["land_note"], "law": "", "checked": C}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        imgs = images(q, r)
        assert any(i.get("plan") for i in imgs) and len(imgs) >= 2, q["id"]
        phs["props"][p["id"]] = {"images": imgs, "credit": "写真：" + CREDIT[q["src"]] + "の掲載", "credit_url": r["url"], "geo_q": geo}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("nagasaki/kumamoto", len(P))


if __name__ == "__main__":
    main()
