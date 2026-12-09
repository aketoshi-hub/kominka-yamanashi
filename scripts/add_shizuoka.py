"""静岡県の古民家（静岡市オクシズ・森町・松崎町の空き家バンク）を properties.json と photo_sources.json に足す。手で選んだもの。
  python3 scripts/add_shizuoka.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
PREF = "静岡県"
C = "2026-12-09"
SB = "https://www.city.shizuoka.lg.jp/documents/51152/"
SC = ("静岡市 住宅政策課 住まい支援係", "054-221-1590")
IZ = "https://izu-iju.jp/wp/wp-content/uploads/"
REPAIR = "掲載資料の注意：登録された空き家は、ほとんどが耐震補強や改修をしていない"


def oku(i, place, geo, no, pdf, **k):
    return dict(id=f"shizuoka-{i}", muni="静岡市", place=place, geo_q=geo, src="okushizuoka", src_no=no, pdf=SB + pdf, url=SB + pdf,
                office=SC[0], tel=SC[1], law=REPAIR, **k)


ITEMS = [
 oku("ikawa10", "葵区口坂本", "静岡県静岡市葵区口坂本", "井川-第10号", "ikawa10_buken.pdf", deal="賃貸", price=None, price_text="月5万円（賃貸）",
     built="明治42年（1909年）", year=1909, structure="木造（耐震補強実施済み）", roof="トタン葺き", floors="2階建て", floor_area=220, land_area=195,
     rooms="1階 居間8畳・和室8畳×3・洋室6畳×2、2階 和室6畳×4", cond=2, cond_note="多少の補修が必要。年に数回使われている",
     features=["明治42年の2階建て、延床220㎡", "耐震補強を実施済み", "倉庫と田んぼつき、駐車5台"], annex="倉庫、田", setting="woods",
     setting_note="井川へ向かう途中、口坂本の山あい。支所まで23km", utilities="簡易水道、LPガス、水洗トイレ", access="バス停まで5.4km、診療所まで15km", hazard="資料に記載なし。地図で確認",
     eye="明治42年の家で、耐震補強が済んでいる。古民家でここまでやってある家は、空き家バンクではまず見ない。部屋は11もあり、月5万円。山の奥なので、車と冬の道の覚悟は要る。そのかわり、補強の費用を持たずに明治の家に住める。", ease=4, ease_note="耐震補強済み"),
 oku("ikawa13", "葵区井川", "静岡県静岡市葵区井川", "井川-第13号", "ikawa13_bukenjoho.pdf", deal="売買・賃貸", price=100, price_text="売却100万円／賃貸 月2万円",
     built="明治（資料には明治1年と記載）", year=None, structure="木造", roof="トタン葺き", floors="2階建て", floor_area=119.83, land_area=277.68,
     cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["買っても100万円、借りても月2万円", "倉庫つき", "南アルプスの入口、井川の集落"], annex="倉庫", setting="village",
     setting_note="井川ダム湖のほとり、南アルプスの入口の集落", hazard="資料に記載なし。地図で確認", utilities="資料で確認",
     eye="静岡市の一番奥、井川。明治の家が100万円で買え、月2万円でも借りられる。資料ははっきり大幅な補修が必要と書いている。直すなら買う、まず住んでみるなら借りる、どちらも選べるのがこの家のいいところ。", ease=1, ease_note="大幅な補修が前提"),
 oku("tamakawa31", "葵区落合", "静岡県静岡市葵区落合", "玉川-第31号", "tamakawa31_bukenjoho.pdf", deal="売買", price=700, price_text="700万円",
     built="大正9年（1920年、母屋）、昭和40年", year=1920, structure="木造", roof="瓦・トタン葺き", floors="2階建て", floor_area=165.28, land_area=409.91,
     cond=2, cond_note="多少の補修が必要", features=["大正9年の母屋", "倉庫と田んぼつき", "安倍川上流、玉川の落合"], annex="倉庫、田", setting="village",
     setting_note="安倍川の支流、玉川地区の落合", hazard="土砂災害警戒区域（掲載資料の記載）", utilities="資料で確認",
     eye="大正9年の母屋に、昭和40年の部分がつながる家。古い母屋のほうに梁と柱の見せ場があるはずなので、改修では母屋を主役にして、昭和の部分は水回りに使うと無駄がない。土砂の警戒区域に入っているので、裏山と沢の位置を現地で見ること。", ease=3, ease_note="母屋と増築部の切り分け"),
 oku("okawa5", "葵区日向（大川）", "静岡県静岡市葵区日向", "大川-第5号", "okawa5_bukkenjoho.pdf", deal="賃貸", price=None, price_text="月1万5千円（賃貸）",
     built="明治（資料には明治1年と記載）", year=None, structure="木造", roof="瓦葺き", floors="平屋", floor_area=125, land_area=320,
     cond=2, cond_note="多少の補修が必要", features=["瓦葺きの平屋", "月1万5千円"], annex="", setting="village",
     setting_note="藁科川の上流、大川地区の日向。お茶の山", hazard="資料に記載なし。地図で確認", utilities="資料で確認",
     eye="明治の瓦葺きの平屋が、月1万5千円。藁科川の奥、茶畑の斜面の集落。家賃がこの額なら、まず1年住んでみて、集落と家と自分の相性を確かめられる。", ease=3, ease_note="賃貸。手を入れる範囲は大家さんと"),
 oku("okawa7", "葵区日向（大川）", "静岡県静岡市葵区日向", "大川-第7号", "86f46ac0f1c546510a0d5417850908c756e8b820.pdf", deal="賃貸", price=None, price_text="月1万円（賃貸）",
     built="昭和15年（1940年）", year=1940, structure="木造", roof="トタン葺き", floors="2階建て", floor_area=111.59, land_area=155.37,
     cond=2, cond_note="多少の補修が必要", features=["昭和15年の2階建て", "月1万円"], annex="", setting="village",
     setting_note="大川地区の日向", hazard="土砂災害特別警戒区域（掲載資料の記載）", utilities="資料で確認",
     eye="昭和15年の家が月1万円。ただ、資料には土砂災害の特別警戒区域とある。安いのには理由があると考えて、大雨のときにどこへ逃げるかを先に決めてから借りること。", ease=3, ease_note="特別警戒区域"),
 oku("okawa8", "葵区日向（大川）", "静岡県静岡市葵区日向", "大川-第8号", "70ee706051bca40b59f768128bb0f157f9bb4142.pdf", deal="賃貸", price=None, price_text="月2万円（賃貸）",
     built="昭和3年（1928年）", year=1928, structure="木造", roof="瓦葺き", floors="平屋", floor_area=91.86, land_area=223.75,
     cond=3, cond_note="大幅な補修が必要（掲載資料の記載）", features=["昭和3年の瓦葺き平屋"], annex="", setting="village",
     setting_note="大川地区の日向", hazard="資料に記載なし。地図で確認", utilities="資料で確認",
     eye="昭和3年の瓦葺きの平屋。資料は大幅な補修が必要と書いている。賃貸で大きな補修が要る家は、誰がどこまで直すかで話が決まる。直すかわりに家賃を下げてもらう、長く借りる約束をする、といった条件を大家さんと詰めること。", ease=1, ease_note="補修の分担を先に決める"),
 oku("okochi1", "葵区有東木", "静岡県静岡市葵区有東木", "大河内-第1号", "84db34a12c4ff0e1f68dfd391fc1620194cbead7.pdf", deal="売買", price=500, price_text="500万円",
     built="大正3年（1914年）、昭和32年・昭和60年代に手入れ", year=1914, structure="木造", roof="瓦・トタン葺き", floors="2階建て", floor_area=152.83, land_area=200.18,
     cond=2, cond_note="多少の補修が必要", features=["大正3年の2階建て", "倉庫と畑つき", "お茶の発祥の地と伝わる有東木"], annex="倉庫、畑", setting="village",
     setting_note="安倍川上流、有東木（うとうぎ）。わさびと茶の里", hazard="土砂災害警戒区域（掲載資料の記載）", utilities="資料で確認",
     eye="有東木はわさび栽培の発祥の地とされる山の集落。大正3年の家に、昭和の手入れが重なっている。畑つきで500万円。わさび田や茶の仕事を手伝いながら暮らす、という入り方ができる土地。", ease=3, ease_note="昭和の手入れ済み"),
 oku("sonota33", "清水区小河内", "静岡県静岡市清水区小河内", "その他-第33号", "sonota33_bukkenjoho.pdf", deal="売買", price=500, price_text="500万円",
     built="大正6年（1917年）", year=1917, structure="木造", roof="瓦葺き", floors="平屋", floor_area=76.03, land_area=280.22,
     cond=2, cond_note="多少の補修が必要", features=["大正6年の瓦葺き平屋", "倉庫つき", "延床76㎡の小さな家"], annex="倉庫", setting="village",
     setting_note="興津川の上流、清水区小河内", hazard="資料に記載なし。地図で確認", utilities="資料で確認",
     eye="大正6年の小さな瓦葺きの平屋。76㎡なら、一人か二人で手が回る。興津川の上流は清水の町まで車で30分ほどで、山の暮らしと町の用事を両立しやすい。", ease=3, ease_note="小さな平屋"),
 dict(id="shizuoka-mori-130", muni="森町", place="三倉", geo_q="静岡県周智郡森町三倉", src="mori", src_no="登録番号130",
      pdf="https://www.town.morimachi.shizuoka.jp/material/files/group/10/130_tanoubukkennsyousai.pdf", url="https://www.town.morimachi.shizuoka.jp/material/files/group/10/130_tanoubukkennsyousai.pdf",
      office="森町 定住推進課 移住交流係", tel="0538-85-6321", deal="売買", price=None, price_text="価格は応相談",
      built="明治17年（1884年）", year=1884, structure="木造", roof="", floors="平屋", floor_area=97.52, land_area=271.07, rooms="5DK（和室8・8・6・3・9畳）",
      cond=3, cond_note="大規模な補修が必要（掲載資料の記載）", features=["明治17年の平屋、和室5間", "トイレは別棟（汲み取り）", "田能入口バス停の近く"], annex="", setting="woods",
      setting_note="太田川の上流、三倉の田能。町の中心から約15km", hazard="資料に記載なし。地図で確認", utilities="水道、プロパンガス、汲み取り（別棟）",
      law="相続財産清算人が管理している物件。売買には家庭裁判所の許可が必要（掲載資料の記載）", access="秋葉バス「田能入口」から約1.5km",
      eye="明治17年、和室が5間並ぶ平屋。持ち主がいなくなり、相続財産清算人が管理している家で、売るには家庭裁判所の許可が要る。手続きに時間はかかるが、そのぶん値段は相談に乗ってもらいやすい。大規模な補修が必要と書かれているので、大工と一緒に見に行くこと。", ease=1, ease_note="大規模な補修と手続き"),
 dict(id="shizuoka-matsuzaki-160", muni="松崎町", place="宮内", geo_q="静岡県賀茂郡松崎町宮内", src="matsuzaki", src_no="物件番号160", url="https://izu-iju.jp/sell/3972/",
      office="株式会社山本優工務店（物件ページの問い合わせフォーム）", tel="", deal="売買", price=350, price_text="350万円",
      built="昭和10年（1935年）", year=1935, structure="木造平屋瓦葺", roof="瓦葺き", floors="平屋", floor_area=73.55, land_area=330.6, rooms="4DK",
      cond=3, cond_note="数年放置され、大幅な補修工事が必要（掲載元の記載）", features=["温泉つき", "町の中心部", "昭和10年の瓦葺き平屋"], annex="", setting="town",
      setting_note="松崎町の中心部、宮内", hazard="資料に記載なし。地図で確認", utilities="温泉あり", access="駐車場あり",
      eye="町の真ん中で、温泉が引いてある昭和10年の平屋。数年放っておかれて傷みは大きい。それでも350万円で、温泉の権利のある家が西伊豆の町なかで手に入る。湯の権利の引き継ぎと、毎年の費用を不動産会社に必ず確かめること。", ease=2, ease_note="大幅な補修が必要"),
 dict(id="shizuoka-matsuzaki-159", muni="松崎町", place="桜田", geo_q="静岡県賀茂郡松崎町桜田", src="matsuzaki", src_no="物件番号159", url="https://izu-iju.jp/sell/3961/",
      office="株式会社山本優工務店（物件ページの問い合わせフォーム）", tel="", deal="売買", price=300, price_text="300万円",
      built="昭和5年（1930年）、昭和59年に増築", year=1930, structure="木造2階建て瓦葺", roof="瓦葺き", floors="2階建て", floor_area=183.83, land_area=253.75,
      cond=2, cond_note="多少の補修が必要", features=["延床184㎡の大きな家", "倉庫つき", "昭和5年、1984年に増築"], annex="倉庫", setting="village",
      setting_note="那賀川沿いの桜田", hazard="資料に記載なし。地図で確認", utilities="資料で確認", access="駐車場あり",
      eye="昭和5年の2階建てで184㎡、倉庫もついて300万円。1984年に建て増ししているので、古い部分と新しい部分がある。大家族か、半分を工房や民宿にする使い方が合う大きさ。", ease=3, ease_note="多少の補修"),
 dict(id="shizuoka-matsuzaki-105", muni="松崎町", place="雲見", geo_q="静岡県賀茂郡松崎町雲見", src="matsuzaki", src_no="物件番号105", url="https://izu-iju.jp/sell/2707/",
      office="株式会社石田不動産（物件ページの問い合わせフォーム）", tel="", deal="売買", price=2680, price_text="2,680万円",
      built="明治36年（1903年）", year=1903, structure="木造平屋", roof="", floors="平屋", floor_area=124.92, land_area=651.22, rooms="5DK", land_note="ほかに東側の裏山491㎡",
      cond=2, cond_note="多少の補修が必要", features=["明治36年の平屋", "雲見海岸まで歩いて5分", "裏山つき、敷地651㎡"], annex="", setting="village",
      setting_note="雲見の漁村、海岸まで歩いて5分", hazard="資料に記載なし。海に近いので津波の想定を地図で確認", utilities="資料で確認", access="駐車場なし",
      eye="明治36年の平屋で、雲見の海まで歩いて5分。富士山を海越しに見る浜として知られる集落。2,680万円は古民家としては高いが、海辺の明治の家に裏山までつく。宿にするなら駐車場がないのが一番の課題になる。", ease=3, ease_note="多少の補修"),
 dict(id="shizuoka-matsuzaki-133", muni="松崎町", place="江奈", geo_q="静岡県賀茂郡松崎町江奈", src="matsuzaki", src_no="物件番号133", url="https://izu-iju.jp/sell/542/",
      office="株式会社伊豆の不動産屋さん（物件ページの問い合わせフォーム）", tel="", deal="売買", price=290, price_text="290万円",
      built="昭和25年（1950年）", year=1950, structure="木造平屋", roof="", floors="平屋", floor_area=69.56, land_area=217.64, rooms="2K＋納戸",
      cond=3, cond_note="3年放置され、大幅な補修が必要（掲載元の記載）", features=["昭和25年の小さな平屋", "町なかに近い"], annex="", setting="town",
      setting_note="松崎町の江奈、町なかに近い", hazard="資料に記載なし。地図で確認", utilities="資料で確認", access="駐車場なし",
      eye="昭和25年、70㎡の小さな平屋。傷みは大きいと書かれている。小さいので、骨組みだけ残してまるごと直しても工事費が膨らみにくい。掲載が古いので、まだ出ているかを最初に確かめること。", ease=2, ease_note="大幅な補修。掲載が古い"),
]
PHOTOS = {
 "shizuoka-matsuzaki-160": ["2026/11/160_1_compressed-1024x768.jpg", "2026/11/160_2_compressed-1024x768.jpg", "2026/11/160_3_compressed-1024x724.jpg", "2026/11/160_4_compressed-1024x768.jpg", "2026/11/160_5_compressed-1024x768.jpg"],
 "shizuoka-matsuzaki-159": ["2026/11/159_1_compressed-1024x768.jpg", "2026/11/159_2_compressed-1024x768.jpg", "2026/11/159_3_compressed-1024x768.jpg", "2026/11/159_4_compressed-1024x768.jpg", "2026/11/159_5_compressed-1024x768.jpg", "2026/11/159_6_compressed-1024x768.jpg", "2026/11/159_7_compressed-1024x724.jpg", "2026/11/159_8_compressed-1024x768.jpg"],
 "shizuoka-matsuzaki-105": ["2024/01/105-1_compressed.jpg", "2024/01/105-2_compressed.jpg", "2024/01/105-3_compressed.jpg", "2024/01/105-plan_compressed.jpg", "2024/01/105-plan_2_compressed.jpg"],
 "shizuoka-matsuzaki-133": ["2021/03/3O5A6903.jpg", "2021/03/3O5A6900.jpg", "2021/03/3O5A6917.jpg", "2021/03/3O5A6907.jpg", "2021/03/3O5A6908.jpg", "2021/03/3O5A6909.jpg", "2021/03/3O5A6910.jpg", "2021/03/3O5A6911.jpg", "2021/03/3O5A6913.jpg"],
}
CREDIT = {"okushizuoka": "写真：静岡市 中山間地域空き家情報バンクの物件資料", "mori": "写真：森町 空き家・空き地バンクの物件資料", "matsuzaki": "写真：松崎町 空き家情報バンク（西伊豆松崎町移住ポータルサイト）の物件ページ"}


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("shizuoka-")}
    for it in ITEMS:
        p = {"beams": "", "land_note": "", "access": "", "rooms": "", "pref": PREF, "checked": C, **it}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if p["id"] in PHOTOS:
            phs["props"][p["id"]] = {"images": [{"url": IZ + u, "caption": "", **({"plan": True} if "plan" in u else {})} for u in PHOTOS[p["id"]]],
                                     "credit": CREDIT[p["src"]], "credit_url": p["url"]}
        elif p.get("pdf"):
            phs["props"][p["id"]] = {"pdf": p["pdf"], "credit": CREDIT[p["src"]], "credit_url": p["pdf"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("shizuoka", len(ITEMS))


if __name__ == "__main__":
    main()
