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


def main():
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
