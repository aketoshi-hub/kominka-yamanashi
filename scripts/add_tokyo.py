"""東京都（檜原村の空家バンク）の古民家を data/properties.json と data/photo_sources.json に足す。手で選んだ3件。
  python3 scripts/add_tokyo.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
PHS = ROOT / "data" / "photo_sources.json"
PREF = "東京都"
B = "https://www.vill.hinohara.tokyo.jp/cmsfiles/contents/0000000/581/"
TAKARA = ("たから不動産事務所（あきる野市）", "042-596-0805")
COMMON = dict(muni="檜原村", src="hinohara", pref=PREF, checked="2026-12-09", structure="木造", hazard="資料に記載なし。檜原村は山の斜面が多いので必ず地図で確認",
              law="現状有姿での引き渡し。移住して改修・家財処分をする場合、村の補助金あり（条件は村の窓口へ）", rooms="間取り図は掲載元の資料で")

ITEMS = [
 dict(id="tokyo-hinohara-32", place="三都郷（大沢）", src_no="物件番号32", lat=35.72665, lng=139.14819, loc_note="赤い円は檜原村役場（本宿）のあたりで、物件の場所そのものではありません。物件は「郷土資料館」バス停から歩いて2分の大沢の集落で、役場から車で数分です。距離は役場付近からの直線距離なので目安にしてください。", deal="売買", price=1480, price_text="1,480万円",
      built="築年不詳", year=None, floors="平屋", floor_area=95.86, land_area=4591.62, land_note="山林などを含む。宅地は299.62㎡",
      cond=2, cond_note="荷物が残る。土間と縁側のある古い造り（写真から）", beams="", features=["土間の台所にかまど、掘りごたつの間（間取り図）", "敷地4,500㎡余り（山林含む）", "土間と長い縁側", "郷土資料館バス停から歩いて2分", "下水道あり"],
      annex="", setting="woods", setting_note="檜原村の奥、郷土資料館のそばの斜面", utilities="プロパンガス、公共簡易水道、下水道", access="JR武蔵五日市駅からバス約35分「郷土資料館」下車、徒歩約2分。駐車2〜3台",
      eye="都内で、土間と縁側の残る平屋に山がついてくる。写真を見ると、ガラス戸の長い縁側に、上がり框の高い土間。檜原の農家の形がそのまま残っている。1,480万円は檜原でも高いが、4,500㎡の土地を東京都の住所で持てると考えれば、比べる相手が違ってくる。バス停から2分で、車がなくても暮らしが組める。",
      ease=3, ease_note="荷物の片付けから", pdf=B + "oozawa32-3.pdf", office=TAKARA[0], tel=TAKARA[1]),
 dict(id="tokyo-hinohara-31", place="下元郷", src_no="物件番号31", lat=35.72369, lng=139.16015, loc_note="赤い円は「和田向」バス停のあたりで、物件の場所そのものではありません。物件はここから歩いて17分ほどの下元郷の山の中です。距離はバス停付近からの直線距離なので、道のりはもう少し長くなります。", deal="売買", price=1250, price_text="1,250万円",
      built="昭和元年（1926年）、平成12年に改築", year=1926, floors="2階建て", floor_area=103.14, land_area=788.46,
      cond=1, cond_note="平成12年に改築済み。すぐ入居可（要相談）", beams="", features=["昭和元年の家を平成12年に改築", "敷地788㎡", "下水道あり", "すぐ入居できる"],
      annex="小屋あり（写真）", setting="woods", setting_note="下元郷、和田向バス停から歩いて17分の山の中", utilities="プロパンガス、公共簡易水道、下水道", access="JR武蔵五日市駅からバス約17分「和田向」下車、徒歩約17分。駐車場あり",
      eye="昭和元年の家を平成12年に大きく直してある。中は板張りとクロスで、古民家らしさは表に出ていない。逆に言えば水回りと床はもう一度やり直さなくていい。天井や壁の一枚裏に昭和の梁が隠れているはずなので、見せたい所だけ開ける改修が合う。武蔵五日市駅からバス17分と、檜原では町に近いほう。",
      ease=4, ease_note="改築済み。見せたい所だけ開ける", pdf=B + "shimomotogou31-2.pdf", office=TAKARA[0], tel=TAKARA[1]),
 dict(id="tokyo-hinohara-19", place="白倉", src_no="物件番号19", lat=35.72665, lng=139.14819, loc_note="赤い円は檜原村役場（本宿）のあたりで、物件の場所そのものではありません。物件は白倉の都道沿い、バス停から歩いて1分の場所です。距離は役場付近からの直線距離なので目安にしてください。", deal="賃貸", price=None, price_text="月3万円（賃貸）",
      built="築年不詳", year=None, floors="2階建て", floor_area=98.18, land_area=181.85,
      cond=1, cond_note="すぐ入居可（要相談）", beams="", features=["月3万円で借りられる", "バス停から歩いて1分", "下水道あり"],
      annex="", setting="town", setting_note="白倉の都道沿い、川に面した集落", utilities="プロパンガス、公共簡易水道、下水道", access="JR武蔵五日市駅からバス約28分、バス停から徒歩約1分。駐車場あり",
      eye="都道沿いに建つ、板張りの古い2階建て。月3万円で借りられるので、古民家に住めるかどうかを買う前に試すにはちょうどいい。賃貸なので大きな改修はできない。大家さんとどこまで手を入れていいかを、契約の前に書面で決めておくこと。",
      ease=2, ease_note="賃貸なので改修は大家さんと相談", pdf=B + "mitsugou19.pdf", office="Ridgeline Works合同会社（檜原村）", tel="042-588-4290"),
]


def main():
    allp = json.loads(PROPS.read_text(encoding="utf-8"))
    old = {p["id"]: p for p in allp if p.get("pref") == PREF}
    props = [p for p in allp if p.get("pref") != PREF]
    phs = json.loads(PHS.read_text(encoding="utf-8"))
    phs["props"] = {k: v for k, v in phs["props"].items() if not k.startswith("tokyo-")}
    for it in ITEMS:
        p = {**COMMON, **it, "url": it["pdf"], "roof": "", "how": ""}
        p.pop("how")
        props.append(p)
        phs["props"][p["id"]] = {"pdf": it["pdf"], "credit": "写真：檜原村 空家登録物件の資料", "credit_url": it["pdf"]}
    PROPS.write_text(json.dumps(props, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    PHS.write_text(json.dumps(phs, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("tokyo", len(ITEMS))


if __name__ == "__main__":
    main()
