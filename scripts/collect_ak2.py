"""愛知・神奈川の山あいの市町村の空き家バンク物件ページを集める（Actions）。data/raw/ak/items_<pref>.json"""
from __future__ import annotations
import json, re, sys, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect_ss2 as ss  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "ak"
KANAGAWA = {
 "相模原市": "https://www.city.sagamihara.kanagawa.jp/kurashi/1026489/sumai/1026511/1016822.html",
 "山北町": "https://www.town.yamakita.kanagawa.jp/category/13-1-2-0-0.html",
 "秦野市": "https://www.city.hadano.kanagawa.jp/soshiki/8/1055/3/3/1816.html",
 "小田原市": "https://www.city.odawara.kanagawa.jp/field/c-planning/housingp/akiya/unoccupied-house/",
 "清川村": "https://www.town.kiyokawa.kanagawa.jp/soshiki/sangyokanko/akiyasumai/akiyajyouhou/2355.htm",
 "愛川町": "https://www.town.aikawa.kanagawa.jp/kurashi/juutaku/akiya/index.html",
 "伊勢原市": "https://www.city.isehara.kanagawa.jp/docs/2024081500097/",
 "県西（家さが見）": "https://ie-sagami.jp/",
 "箱根町": "https://www.hakonetown-akiyabank.com/",
 "三浦市": "https://www.city.miura.kanagawa.jp/soshiki/toshikeikakuka/5/1/151.html",
}
AICHI_WANT = re.compile(r"豊田|新城|設楽|東栄|豊根|岡崎|瀬戸|犬山|蒲郡|田原|南知多|西尾|豊川")


def aichi_links():
    s, f, _ = ss.soup("https://www.mlit.go.jp/totikensangyo/const/akiyabank_link.html")
    found, on = {}, False
    for el in s.find_all(["h2", "h3", "h4", "th", "td", "li", "a", "p", "dt", "dd"]):
        t = el.get_text(" ", strip=True)
        if el.name in ("h2", "h3", "h4") or (el.name in ("th", "dt") and len(t) < 8):
            on = "愛知" in t or (on and not re.search(r"[都道府県]$", t))
        if el.name == "a" and el.get("href"):
            if AICHI_WANT.search(t) and ("愛知" in t or on or True):
                found.setdefault(t[:30], urllib.parse.urljoin(f, el["href"]))
    return found


ROUND3 = {
 "kanagawa3": {
  "秦野市": "https://www.tanzawalife.net/vacanthousedatabase.html",
  "愛川町": "https://www.town.aikawa.kanagawa.jp/kurashi/juutaku/akiya/7008.html",
  "相模原市": "https://www.city.sagamihara.kanagawa.jp/kurashi/1026489/sumai/1026511/1016822.html",
  "箱根町": "https://www.hakonetown-akiyabank.com/house",
  "小田原市": "https://ie-sagami.jp/search_odawara/",
  "南足柄市": "https://ie-sagami.jp/search_minamiashigara/",
  "真鶴町": "https://www.town.manazuru.kanagawa.jp/soshiki/toshikeikaku/toshikeikaku/2079.html",
  "湯河原町": "https://ie-sagami.jp/search_yugawara/",
  "里まっち": "https://satomatch.net/",
 },
 "aichi3": {
  "新城市": "https://www.city.shinshiro.lg.jp/kurashi/jyutaku-tochi/index.html",
  "豊根村": "https://www.vill.toyone.aichi.jp/news.html",
  "豊田市": "https://www.city.toyota.aichi.jp/kurashi/sumai/akiya/index.html",
  "おいでん": "https://www.oiden-sanson.jp/",
 },
}


TB = "https://www.city.toyota.aichi.jp/sumaikankyo/sumaitochi/teiju/1073799/ijyubank/1028003/"
ROUND4 = {"aichi4": {"旭": TB + "1028004.html", "足助": TB + "1028005.html", "稲武": TB + "1028006.html", "小原": TB + "1028007.html",
                     "下山": TB + "1028008.html", "石野": TB + "1028009.html", "松平": TB + "1028010.html", "藤岡": TB + "1028012.html"}}


def main():
    if "--r4" in sys.argv:
        ROUND3.clear()
        ROUND3.update(ROUND4)
        sys.argv.append("--r3")
    if "--r3" in sys.argv:
        OUT.mkdir(parents=True, exist_ok=True)
        for pref, d in ROUND3.items():
            res = {}
            for name, url in d.items():
                res[name] = ss.crawl(name, url)
                print(pref, name, len(res[name]))
            (OUT / f"items_{pref}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        al = aichi_links()
    except Exception as ex:
        al = {"_error": str(ex)}
    (OUT / "aichi_links.json").write_text(json.dumps(al, ensure_ascii=False, indent=1), encoding="utf-8")
    print("aichi links", al)
    res = {}
    for name, url in al.items():
        if name.startswith("_"):
            continue
        res[name] = ss.crawl(name, url)
        print("aichi", name, len(res[name]))
    (OUT / "items_aichi.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    res = {}
    for name, url in KANAGAWA.items():
        res[name] = ss.crawl(name, url)
        print("kanagawa", name, len(res[name]))
    (OUT / "items_kanagawa.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
