"""東京都の空き家バンクを探す（GitHub Actions で実行、下調べ用）。出力は data/raw/tokyo/crawl.json"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get, page_rec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "tokyo"
SEEDS = {
    "奥多摩町": "https://www.town.okutama.tokyo.jp/",
    "檜原村": "https://www.vill.hinohara.tokyo.jp/",
    "青梅市": "https://www.city.ome.tokyo.jp/",
    "あきる野市": "https://www.city.akiruno.tokyo.jp/",
    "日の出町": "https://www.town.hinode.tokyo.jp/",
    "八王子市": "https://www.city.hachioji.tokyo.jp/",
    "瑞穂町": "https://www.town.mizuho.tokyo.jp/",
    "大島町": "https://www.town.oshima.tokyo.jp/",
    "八丈町": "https://www.town.hachijo.tokyo.jp/",
    "新島村": "https://www.niijima.com/",
    "三宅村": "https://www.vill.miyake.tokyo.jp/",
    "東京都": "https://www.juutakuseisaku.metro.tokyo.lg.jp/",
}
KEY = re.compile(r"空き?家.{0,6}(バンク|情報|物件)|定住.{0,6}(住宅|バンク)|移住.{0,6}(住まい|物件|住宅)|akiya", re.I)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for name, seed in SEEDS.items():
        try:
            top = page_rec(seed)
        except Exception as ex:
            res[name] = {"seed": seed, "error": str(ex)}
            print("fail", name, ex)
            continue
        cand = []
        for t, h in top.get("links", []):
            if (KEY.search(t) or KEY.search(h)) and h not in [c[1] for c in cand]:
                cand.append((t, h))
        pages = []
        for t, h in cand[:6]:
            try:
                r = page_rec(h, t)
            except Exception as ex:
                r = {"text": t, "url": h, "error": str(ex)}
            pages.append(r)
            # 2段目：ページ内の空き家リンク
            for t2, h2 in [l for l in r.get("links", []) if KEY.search(l[0]) or re.search(r"bukken|物件", l[0])][:6]:
                if h2 in [p["url"] for p in pages]:
                    continue
                try:
                    pages.append(page_rec(h2, t2))
                except Exception as ex:
                    pages.append({"text": t2, "url": h2, "error": str(ex)})
                time.sleep(0.7)
            time.sleep(1)
        res[name] = {"seed": top["url"], "title": top.get("title"), "nlinks": len(top.get("links", [])), "pages": pages}
        print(name, len(cand), len(pages))
    (OUT / "crawl.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
