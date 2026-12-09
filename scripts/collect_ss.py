"""静岡・埼玉の空き家バンクを下調べ（Actions で実行）。data/raw/ss/*.json"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "ss"
SEEDS = {
    "shizuoka": ["https://www.pref.shizuoka.jp/kurashikankyo/kenchiku/garden/1043290.html"],
    "saitama": ["https://www.pref.saitama.lg.jp/a1107/akiyabanku.html", "https://www.pref.saitama.lg.jp/b0112/tikisinko/izyu.html"],
}
KEY = re.compile(r"空き?家|バンク|物件|akiya|bank|移住|定住", re.I)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for pref, urls in SEEDS.items():
        res = []
        seen = set()
        for u in urls:
            try:
                top = page_rec(u)
            except Exception as ex:
                res.append({"url": u, "error": str(ex)})
                continue
            res.append(top)
            for t, h in top.get("links", []):
                if h in seen or not h.startswith("http") or h.lower().endswith((".pdf", ".xlsx", ".docx")):
                    continue
                if not KEY.search(t + h):
                    continue
                if "pref." in urllib.parse.urlparse(h).netloc and "akiya" not in h:
                    continue
                seen.add(h)
                try:
                    r = page_rec(h, t)
                    r["body"] = r.get("body", "")[:4000]
                    r["links"] = [l for l in r.get("links", []) if KEY.search(l[0] + l[1])][:120]
                except Exception as ex:
                    r = {"text": t, "url": h, "error": str(ex)}
                res.append(r)
                print(pref, t[:30], h[:80], r.get("title", r.get("error", ""))[:40])
                time.sleep(0.8)
                if len(res) > 70:
                    break
        (OUT / f"{pref}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
