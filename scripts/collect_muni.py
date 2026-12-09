"""府県の移住サイトの市町村ページから、各市町村の空き家バンクをたどる（Actions）。data/raw/muni/{pref}.json
引数: okayama,hiroshima,hokkaido など"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "muni"
CONF = {
    "okayama": ("https://www.okayama-iju.jp/info-municipality/info-municipality.html", r"okayama-iju\.jp/(info-)?municipality/[^/]+/?(index\.html)?$|okayama-iju\.jp/info-municipality/[^/]+\.html$"),
    "hiroshima": ("https://www.hiroshima-hirobiro.jp/shimachi/", r"hiroshima-hirobiro\.jp/shimachi/[a-z_]+/[a-z_]+\.html$"),
    "hokkaido": ("https://www.hokkaido-akiya.com/", r"hokkaido-akiya\.com/.*(list|search|bukken|akiya)"),
}
AK = re.compile(r"空き?家|空家|バンク|akiya|bank|住まい|住宅情報", re.I)
ITEM = re.compile(r"物件|No\.?|番号|詳細|一覧|売買|賃貸|\.pdf$", re.I)
SKIP = ("facebook", "twitter", "instagram", "youtube", "line.me", "x.com", "google.", "homes.co.jp", "athome")


def rec(u, t=""):
    try:
        r = page_rec(u, t)
        r["body"] = r.get("body", "")[:5000]
        return r
    except Exception as ex:
        return {"url": u, "text": t, "error": str(ex)}
    finally:
        time.sleep(0.7)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for pref in sys.argv[1].split(","):
        top, pat = CONF[pref]
        t0 = rec(top)
        out = {"top": t0, "munis": []}
        seen = {top}
        mlinks = []
        for t, h in t0.get("links", []):
            h = h.split("#")[0]
            if re.search(pat, h) and h not in seen:
                seen.add(h); mlinks.append((t, h))
        print(pref, "muni pages", len(mlinks), flush=True)
        for t, h in mlinks[:80]:
            m = rec(h, t)
            m["akiya"] = []
            for t2, h2 in m.get("links", []):
                if h2 in seen or not h2.startswith("http") or any(s in h2 for s in SKIP) or not AK.search(t2 + h2):
                    continue
                seen.add(h2)
                if h2.lower().endswith(".pdf"):
                    m["akiya"].append({"url": h2, "text": t2, "ct": "pdf"}); continue
                a = rec(h2, t2)
                a["items"] = []
                for t3, h3 in a.get("links", [])[:300]:
                    if h3 in seen or not h3.startswith("http") or any(s in h3 for s in SKIP) or not ITEM.search(t3 + h3):
                        continue
                    if urllib.parse.urlparse(h3).netloc != urllib.parse.urlparse(a.get("url", h2)).netloc and not h3.endswith(".pdf"):
                        continue
                    seen.add(h3)
                    if len(a["items"]) < 25:
                        a["items"].append({"url": h3, "text": t3} if h3.lower().endswith(".pdf") else rec(h3, t3))
                a["links"] = [l for l in a.get("links", []) if AK.search(l[0] + l[1]) or ITEM.search(l[0] + l[1])][:200]
                m["akiya"].append(a)
                print(pref, t[:12], "|", t2[:20], h2[:80], len(a["items"]), flush=True)
            m["links"] = [l for l in m.get("links", []) if AK.search(l[0] + l[1])][:60]
            out["munis"].append(m)
            (OUT / f"{pref}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
