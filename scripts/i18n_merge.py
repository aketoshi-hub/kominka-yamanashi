"""訳を data/i18n/{lang}.json の props に足す。
使い方: python3 scripts/i18n_merge.py en batch.json
batch.json は {物件ID: {place, title, eye, features, ...}}。価格（price）と築年（built）は書かなければ元データから作る。
書いた場合も、金額と年が日本語版と合っているかを照合し、合わなければ止める。
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
P = {p["id"]: p for p in json.load(open(ROOT / "data/properties.json", encoding="utf-8"))}
NUM = {"en": "{:,}", "fi": "{:,}", "zh-hant": "{:,}"}


class _Shift:
    """2つ目以降の候補のグループ番号を2つずらして読む。"""
    def __init__(self, m):
        self.m = m

    def group(self, i):
        return self.m.group(i + 2)


def ja_amounts(s):
    """日本語の金額表記から円の値を全部取り出す（3,000万円 / 月3万2千円 / 73,000円 / 2.5万円）。"""
    s = s.replace(",", "").replace("，", "")
    out = []
    for m in re.finditer(r"(\d+)万(\d{1,4})円|(\d+(?:\.\d+)?)万(?:(\d)千)?(?:円)?|(\d+)千円|(\d{4,})円", s):
        if m.group(2):
            out.append(int(m.group(1)) * 10000 + int(m.group(2)))
            continue
        m = _Shift(m)
        if m.group(1):
            out.append(round(float(m.group(1)) * 10000 + (int(m.group(2)) * 1000 if m.group(2) else 0)))
        elif m.group(3):
            out.append(int(m.group(3)) * 1000)
        else:
            out.append(int(m.group(4)))
    return sorted(set(out))


def tr_amounts(s):
    s2 = s.replace("\u202f", " ").replace("\xa0", " ")
    out = []
    for m in re.finditer(r"¥\s?([\d,]+(?:\.\d+)?)(\s?(?:million|milj\.|萬))?|([\d,]+(?:\.\d+)?)(\s?million) yen|([\d,]+(?:\.\d+)?)\s?(?:萬)?日圓|([\d ,]+)\s?jeniä", s2):
        g = m.group(1) or m.group(3) or m.group(5) or m.group(6)
        v = float(g.replace(",", "").replace(" ", ""))
        if (m.group(2) and m.group(2).strip()) in ("million", "milj.") or m.group(4):
            v *= 1_000_000
        elif "萬" in m.group(0):
            v *= 10000
        out.append(round(v))
    return sorted(set(out))


def is_rent(p):
    return "賃" in p.get("deal", "") and "売" not in p.get("deal", "")


_TW = str.maketrans("県区沢広浜栄竜渓辺関豊塩条桜駅黒帰発歳鉄図様戸徳恵来万与両仏円国実宝単営学将当応楽気浅滝灯炉狭畳礼稲穂糸経緑縄継舗芸薬蔵処覚読譲軽郷鉱録隠険隣頼顕駆験黄斎乗亀弁号台団壱売姫寿対専岳峡巣庁廃弾悪拝挙数断旧曽横歩毎浄渋温湾満焼猟総縁聴荘蛍装触説遅遥鋳雑霊静鶏麦絵剣権観観鳥島齢",
                     "縣區澤廣濱榮龍溪邊關豐鹽條櫻驛黑歸發歲鐵圖樣戶德惠來萬與兩佛圓國實寶單營學將當應樂氣淺瀧燈爐狹疊禮稻穗絲經綠繩繼舖藝藥藏處覺讀讓輕鄉鑛錄隱險鄰賴顯驅驗黃齋乘龜辨號臺團壹賣姬壽對專嶽峽巢廳廢彈惡拜舉數斷舊曾橫步每淨澀溫灣滿燒獵總緣聽莊螢裝觸說遲遙鑄雜靈靜雞麥繪劍權觀観鳥島齡")


def tw(s):
    return (s or "").translate(_TW)


HAZ_NONE = {"en": "Not stated in the document. Check the hazard map.", "zh-hant": "資料未記載，請查看災害潛勢地圖。", "fi": "Ei mainita aineistossa. Tarkista vaarakartta."}


def auto_price(p, lang):
    jt = p.get("price_text", "")
    am = ja_amounts(jt)
    if p.get("price") and len(am) == 1 and not is_rent(p) and re.fullmatch(r"[\d,\.]+万円", jt.strip()):
        v = am[0]
        return {"en": f"¥{v:,}", "zh-hant": f"{v:,}日圓", "fi": f"{v:,} jeniä".replace(",", " ")}[lang]
    m = re.fullmatch(r"(?:賃貸\s*)?月([\d\.]+万(?:\d千)?円|[\d,]+円)(?:（賃貸）)?", jt.strip())
    if m and len(am) == 1:
        v = am[0]
        return {"en": f"¥{v:,} / month (rent)", "zh-hant": f"每月{v:,}日圓（出租）", "fi": f"{v:,} jeniä / kk (vuokra)".replace(",", " ")}[lang]
    return None


def auto_built(p, lang):
    y = p.get("year")
    b = p.get("built", "")
    if not y:
        return None
    approx = bool(re.search(r"ごろ|頃|推定|約|伝聞|以前|以上|初期|後期|中期|末", b))
    if lang == "en":
        return f"Around {y}" if approx else str(y)
    if lang == "zh-hant":
        return f"約{y}年" if approx else f"{y}年"
    return f"Noin {y}" if approx else str(y)


def check(pid, t, lang):
    p = P[pid]
    errs = []
    ja, tr = ja_amounts(p.get("price_text", "")), tr_amounts(t.get("price", ""))
    if ja != tr:
        errs.append(f"price {p.get('price_text')} vs {t.get('price')}")
    if p.get("year") and str(p["year"]) not in t.get("built", ""):
        errs.append(f"built {p.get('built')} vs {t.get('built')}")
    return errs


EN_PLACE = {k: v.get("place", "") for k, v in json.load(open(ROOT / "data/i18n/en.json", encoding="utf-8"))["props"].items()}


def main(lang, batch_file):
    f = ROOT / "data/i18n" / f"{lang}.json"
    d = json.load(open(f, encoding="utf-8"))
    batch = json.load(open(batch_file, encoding="utf-8"))
    bad = []
    for pid, t in batch.items():
        if pid not in P:
            bad.append(f"{pid}: not in properties"); continue
        p = P[pid]
        if not t.get("price"):
            t["price"] = auto_price(p, lang)
            if not t["price"]:
                bad.append(f"{pid}: write price by hand ({p.get('price_text')})"); continue
        if not t.get("built"):
            t["built"] = auto_built(p, lang) or {"en": "Unknown", "zh-hant": "不詳", "fi": "Ei tiedossa"}[lang]
        if lang == "zh-hant" and not t.get("place"):
            t["place"] = tw(p.get("place"))
        if lang == "fi" and not t.get("place"):
            t["place"] = EN_PLACE.get(pid, "")
        if not t.get("hazard") and (p.get("hazard") or "").startswith("資料に記載なし"):
            t["hazard"] = HAZ_NONE[lang]
        if not t.get("office"):
            t["office"] = {"en": "Listing office (Japanese only)", "zh-hant": "刊登窗口（僅日文）", "fi": "Ilmoituksen yhteystaho (vain japaniksi)"}[lang]
        for x in check(pid, t, lang):
            bad.append(f"{pid}: {x}")
        for k in ["place", "title", "eye"]:
            if not t.get(k):
                bad.append(f"{pid}: missing {k}")
    if bad:
        print("\n".join(bad)); sys.exit(1)
    order = ["place", "title", "price", "built", "eye", "features", "setting_note", "cond_note", "utilities", "hazard", "annex", "law", "office", "access"]
    for pid, t in batch.items():
        d["props"][pid] = {k: t[k] for k in order if k in t} | {k: v for k, v in t.items() if k not in order}
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{lang}: +{len(batch)} -> {len(d['props'])}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
