"""岡山・広島・北海道・大阪・奈良・千葉の空き家バンクを下調べ（Actions で実行）。data/raw/six/*.json
国交省の空き家バンク一覧と各府県・移住サイトを入口に、空き家・物件に関わるリンクを2段たどる。"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "six"
SEEDS = {
    "okayama": ["https://www.okayama-iju.jp/", "https://www.okayama-iju.jp/akiya/"],
    "hiroshima": ["https://www.hiroshima-hirobiro.jp/", "https://www.hiroshima-hirobiro.jp/akiya/"],
    "hokkaido": ["https://www.pref.hokkaido.lg.jp/kn/ksd/akiyataisaku.html"],
    "osaka": ["https://www.pref.osaka.lg.jp/o130160/jumachi/osaka-sumai/bank_tel.html"],
    "nara": ["https://www.pref.nara.jp/item/229095.htm", "https://www.pref.nara.jp/"],
    "chiba": ["https://www.pref.chiba.lg.jp/juutaku/seisaku/akiya/akiyataisaku.html", "https://www.chisou.go.jp/iikamo/search/area12.html"],
}
KEY = re.compile(r"空き?家|バンク|物件|akiya|bank|移住|定住|住まい", re.I)
SKIP = ("facebook", "twitter", "instagram", "youtube", "line.me", "x.com", "google.")


def crawl(urls, limit=80):
    res, seen = [], set(urls)
    for u in urls:
        try:
            top = page_rec(u)
        except Exception as ex:
            res.append({"url": u, "error": str(ex)})
            continue
        top["body"] = top.get("body", "")[:3000]
        res.append(top)
        for t, h in top.get("links", []):
            if h in seen or not h.startswith("http") or any(s in h for s in SKIP):
                continue
            if h.lower().endswith((".xlsx", ".docx", ".jpg", ".png")) or not KEY.search(t + h):
                continue
            seen.add(h)
            if h.lower().endswith(".pdf"):
                res.append({"text": t, "url": h, "ct": "pdf"})
                continue
            try:
                r = page_rec(h, t)
                r["body"] = r.get("body", "")[:2500]
                r["links"] = [l for l in r.get("links", []) if KEY.search(l[0] + l[1])][:150]
            except Exception as ex:
                r = {"text": t, "url": h, "error": str(ex)}
            res.append(r)
            print(t[:30], h[:90], r.get("title", r.get("error", ""))[:40], flush=True)
            time.sleep(0.6)
            if len(res) > limit:
                return res
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else list(SEEDS) + ["mlit"]
    if "mlit" in want:
        try:
            r = page_rec("https://www.mlit.go.jp/totikensangyo/const/akiyabank_link.html")
            (OUT / "mlit.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
        except Exception as ex:
            print("mlit", ex)
    for pref in want:
        if pref in SEEDS:
            (OUT / f"{pref}.json").write_text(json.dumps(crawl(SEEDS[pref]), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
