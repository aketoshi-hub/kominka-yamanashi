"""埼玉県の古民家（飯能市空き家バンク・ちちぶ空き家バンク）を properties.json と photo_sources.json に足す。手で選んだもの。
  python3 scripts/add_saitama.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
PREF = "埼玉県"
C = "2026-12-09"
HB = "https://www.city.hanno.lg.jp/material/files/group/36/"
CB = "https://chichibuakiyabank.com/property/"
UP = "https://chichibuakiyabank.com/wp-content/uploads/"
CHI_LAW = "現況のまま引き渡し、境界の明示なし（掲載元の記載）。問い合わせはサイトの利用者登録のあとフォームから"


def hanno(no, pdf, **k):
    return dict(id=f"saitama-hanno-{no.lower()}", muni="飯能市", src="hanno", src_no=f"登録番号{no}", pdf=HB + pdf, url=HB + pdf,
                office="飯能市 建築課（担当の宅建業者 平沼株式会社）", tel="042-986-5078", deal="売買", **k)


def chichibu(no, pid, muni, agent, atel, **k):
    return dict(id=f"saitama-chichibu-{pid}", muni=muni, src="chichibu", src_no=f"物件番号{no}", url=CB + pid,
                office=f"{agent}（物件ページのフォームから）", tel=atel, deal="売買", law=CHI_LAW, **k)


ITEMS = [
 hanno("S6-13", "S6-13.pdf", place="大字北川", geo_q="埼玉県飯能市大字北川", price=800, price_text="800万円",
       built="不明（建築後100年以上）", year=None, structure="木造", roof="杉皮葺き", floors="2階建て", floor_area=253.71, land_area=380.16,
       rooms="8DK（和室8畳が5間、10畳1間、洋室3間）", annex="物置2か所（物置を含めると延床387㎡）", cond=1, cond_note="定期的に手入れされている（掲載資料の記載）",
       features=["建てて100年以上、杉皮葺きの2階建て", "8DK、延床254㎡", "水は山の水、駐車2台以上"], setting="woods",
       setting_note="奥武蔵の北川、西吾野駅から4.4km。眺めのいい山の中腹", utilities="電気、プロパンガス、水道なし（山の水）、単独浄化槽・水洗トイレ、灯油の風呂",
       access="西武池袋線 西吾野駅まで4.4km、市役所まで23km", hazard="資料に記載なし。地図で確認", law="都市計画区域外。建て替えるときは今の法令に合わせる必要がある",
       eye="屋根が杉皮葺きのまま残る百年の家。奥武蔵でもここまで古い葺き方が見られる家はもう少ない。持ち主がずっと手入れしてきたので、空き家にありがちな荒れはない。8DKを全部使う必要はなく、半分を寝かせておいて、住みながら少しずつ開けていける大きさ。水道は通っていない。山の水で暮らす覚悟と、水量が落ちる季節の備えは要る。", ease=4, ease_note="手入れされている。水は山の水"),
 hanno("S5-19", "S5-19_.pdf", place="大字井上", geo_q="埼玉県飯能市大字井上", price=980, price_text="980万円",
       built="不明（建築後約100年、一部改築あり）", year=None, structure="木造", roof="杉皮葺き（瓦葺き）", floors="2階建て", floor_area=213.22, land_area=478.78,
       rooms="6DK（和室6畳3間・10畳2間、居間8畳）、土間、蚕室", annex="倉庫、車庫", cond=1, cond_note="定期的に手入れされている（掲載資料の記載）",
       features=["土間と蚕室が残る百年の家", "公共水道、駐車2台以上", "東吾野駅から2.8km、国道沿い"], setting="village",
       setting_note="高麗川沿いの井上、国道299号沿い", utilities="電気、プロパンガス、公共水道、単独浄化槽・水洗トイレ（男女）、灯油の風呂",
       access="西武池袋線 東吾野駅まで2.8km、病院・小中学校まで2km台", hazard="土砂災害警戒区域（イエローゾーン、掲載資料の記載）", law="都市計画区域外",
       eye="土間と、蚕を飼っていた部屋がそのまま残る家。土間は作業場にも店にもなる。国道沿いで駅まで3km弱、学校も病院も近いので、古民家としては暮らしの便がいい。そのぶん値段は980万円と強気。裏山が警戒区域に入っているので、どの斜面が指定されているかを地図で見ておくこと。", ease=4, ease_note="手入れされている。土砂の警戒区域"),
 chichibu("小鹿-116", "25132", "小鹿野町", "有限会社若林建築所", "0120-23-3073", place="藤倉", geo_q="埼玉県秩父郡小鹿野町藤倉",
          price=120, price_text="120万円", built="不明", year=None, structure="木造", roof="", floors="2階建て", floor_area=116, land_area=2753,
          rooms="母屋4DK、別棟（離れ）3DK。風呂とトイレは外の別棟", annex="離れ、外の風呂・トイレ、坂の下に車庫", cond=2, cond_note="多少の補修が必要（掲載元の記載）",
          features=["土間玄関とお蚕部屋が残る", "畑と山つき、土地2,753㎡", "120万円"], setting="woods",
          setting_note="小鹿野町の奥、藤倉。町役場まで17km", utilities="電気、プロパンガス、地区水道、汲み取り、雑排水は直流し",
          access="町役場まで17.4km", hazard="資料に記載なし。地図で確認", land_note="畑（農地）が含まれるので、買うには農地法3条の許可が要る",
          eye="土間の玄関から入って、奥にお蚕部屋が残る秩父の山の家。畑と山がついて2,753㎡、それで120万円。風呂とトイレは外の別棟、雑排水は流しっぱなしと、暮らしの設備は昔のまま。水回りを母屋に取り込む工事が最初の大仕事になる。畑があるので農業委員会の許可を先に確かめること。住む人だけに売る、民泊はお断りと業者がはっきり書いている。", ease=2, ease_note="水回りの作り直しが前提"),
 chichibu("小鹿-85", "19669", "小鹿野町", "有限会社若林建築所", "0120-23-3073", place="両神薄", geo_q="埼玉県秩父郡小鹿野町両神薄",
          price=120, price_text="120万円", built="不明", year=None, structure="木造", roof="", floors="2階建て", floor_area=162, land_area=218,
          rooms="4DK＋物置3か所（1階 台所・風呂・居間10畳・和室4畳・6畳、2階 和室6畳・物置）", annex="車庫（軽自動車を縦に2台）、物置", cond=2, cond_note="多少の補修が必要（掲載元の記載）",
          features=["家の前の川でヤマメがとれる", "車庫つき", "町の空き家改修補助（2分の1、上限60万円）が使える"], setting="woods",
          setting_note="両神山のふもと、薄（すすき）川沿い。道の駅両神温泉薬師の湯まで車で15分", utilities="電気、プロパンガス、沢水、汲み取り、灯油の風呂",
          access="町役場まで車で20分", hazard="資料に記載なし。川沿いなので浸水と土砂を地図で確認",
          eye="両神山のふもと、家の前の川でヤマメがとれる。業者は昭和アンティークと書いていて、建具や照明に昭和の家の手ざわりが残っている。水は沢水で、トイレは汲み取り。120万円で買って、町の改修補助で水回りを直す、という組み立てが現実的。", ease=3, ease_note="沢水と汲み取り"),
 chichibu("小鹿-102", "21970", "小鹿野町", "株式会社丸晃住販", "0494-23-1515", place="飯田", geo_q="埼玉県秩父郡小鹿野町飯田",
          price=200, price_text="200万円", built="不明（相当に古い、と掲載元の記載）", year=None, structure="木造", roof="", floors="平屋（2階に養蚕部屋）", floor_area=112, land_area=3349,
          rooms="", annex="山林", cond=3, cond_note="大幅な補修が必要（掲載元の記載）。室内の写真は持ち主の意向で出ていない",
          features=["山林つき、土地3,349㎡", "2階に養蚕部屋", "公営水道と浄化槽"], setting="woods",
          setting_note="小鹿野町飯田の山里。町の中心まで車ですぐ", utilities="公営水道、浄化槽、電気",
          access="町の中心部まで車で行ける距離", hazard="資料に記載なし。山林が続くので土砂を地図で確認",
          eye="登記は平屋だが、屋根裏に養蚕の部屋がある秩父の典型の造り。中の写真は出ていないので、見に行くまで何もわからない。そのかわり山林が千坪ついて200万円。薪を自分の山から取って冬を越す、そういう暮らしをしたい人向けの家。傷みは大きいと業者が書いているので、大工か設計者と一緒に見ること。", ease=1, ease_note="大幅な補修。中は現地で確認"),
 chichibu("皆-97", "23175", "皆野町", "松崎住宅産業", "0494-24-4756", place="下田野", geo_q="埼玉県秩父郡皆野町下田野",
          price=390, price_text="390万円", built="昭和25年1月（推定）", year=1950, structure="木造", roof="", floors="平屋", floor_area=64, land_area=245,
          rooms="和室6畳（居間）・8畳、洋室6畳、納戸4.5畳・4畳", annex="シャッターつきガレージ、畑53㎡・山林127㎡", cond=2, cond_note="補修が必要（掲載元の記載）",
          features=["昭和25年の平屋、64㎡", "ガレージと小さな畑つき", "長瀞のライン下りまで2.5km"], setting="village",
          setting_note="皆野町の下田野、荒川と長瀞に近い山里", utilities="公営水道、プロパンガス、浄化槽、灯油の風呂",
          access="秩父鉄道 親鼻駅まで約3km、花園ICまで約17km", hazard="資料に記載なし。地図で確認", land_note="畑と山林は農地法の許可が要る（自分で耕すなどの条件あり）",
          eye="昭和25年の小さな平屋。時代ごとに手が入っていて、直せばまだ使えると業者は書いている。64㎡なら、一人でDIYしても終わりが見える。シャッターつきのガレージがあるので、車やバイクをいじりながら暮らしたい人にちょうどいい。長瀞まで車で5分ほど。", ease=3, ease_note="小さな平屋。DIY向き"),
]
PHOTOS = {
 "saitama-chichibu-25132": ["2026/10/IMG_2324.jpeg", "2026/10/IMG_2327.jpeg", "2026/10/IMG_2329.jpeg", "2026/10/IMG_2332.jpeg", "2026/10/IMG_2330.jpeg", "2026/10/IMG_2334.jpeg", "2026/10/IMG_2335.jpeg", "2026/10/IMG_2337.jpeg"],
 "saitama-chichibu-19669": ["2025/06/line_oa_chat_250618_164432_group_3-1024x768.jpg", "2025/06/line_oa_chat_250618_164432_group_6-768x1024.jpg", "2025/06/line_oa_chat_250618_164432_group_5-768x1024.jpg", "2025/06/line_oa_chat_250618_164432_group_1-1024x768.jpg", "2025/06/line_oa_chat_250618_164434_group_5-768x1024.jpg", "2025/06/line_oa_chat_250618_164437_group_5-1024x768.jpg", "2025/06/line_oa_chat_250618_164432_group_2-1024x768.jpg", "2025/06/line_oa_chat_250618_164437_group_2-1024x768.jpg"],
 "saitama-chichibu-21970": ["2026/01/IMG_6399-766x1024.jpeg", "2026/01/IMG_6409-766x1024.jpeg", "2026/01/IMG_6398-766x1024.jpeg", "2026/01/IMG_6400-766x1024.jpeg", "2026/01/IMG_6403-766x1024.jpeg", "2026/01/IMG_6402-766x1024.jpeg", "2026/01/IMG_6401-766x1024.jpeg", "2026/01/IMG_6404-766x1024.jpeg"],
 "saitama-chichibu-23175": ["2026/04/DSCN8237-1024x768.jpg", "2026/05/20260602_134904.jpg", "2026/04/DSCN8239-1024x768.jpg", "2026/04/DSCN8255-1024x768.jpg", "2026/04/DSCN8259-1024x768.jpg", "2026/05/20260602_134722.jpg", "2026/05/20260602_134850-1024x768.jpg", "2026/04/DSCN8240-1024x768.jpg"],
}
CREDIT = {"hanno": "写真：飯能市空き家バンクの物件資料", "chichibu": "写真：ちちぶ空き家バンクの物件ページ"}


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("saitama-")}
    for it in ITEMS:
        p = {"beams": "", "land_note": "", "access": "", "rooms": "", "pref": PREF, "checked": C, **it}
        p["lat"], p["lng"] = old.get(p["id"], {}).get("lat"), old.get(p["id"], {}).get("lng")
        props.append(p)
        if p["id"] in PHOTOS:
            phs["props"][p["id"]] = {"images": [{"url": UP + u, "caption": ""} for u in PHOTOS[p["id"]]],
                                     "credit": CREDIT[p["src"]], "credit_url": p["url"]}
        elif p.get("pdf"):
            phs["props"][p["id"]] = {"pdf": p["pdf"], "credit": CREDIT[p["src"]], "credit_url": p["pdf"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("saitama", len(ITEMS))


if __name__ == "__main__":
    main()
