"""入口の候補URLを取ってみる（Actions）。data/raw/six/probe.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec
U = ["https://www.homes.co.jp/akiyabank/", "https://www.homes.co.jp/akiyabank/okayama/", "https://www.homes.co.jp/akiyabank/b-45680/",
     "https://www.hokkaido-akiya.com/", "http://bank.osaka-sumai-refo.com/", "https://chihaya-class.com/archives/category/akiya_news",
     "https://www.okayama-iju.jp/support-okayama-pref/housing-support.html", "https://www.hiroshima-hirobiro.jp/help/"] + \
    [f"https://www.chisou.go.jp/iikamo/search/area{n:02d}.html" for n in (1, 27, 29, 33, 34)]
out = []
for u in U:
    try:
        r = page_rec(u); r["body"] = r.get("body", "")[:5000]
    except Exception as ex:
        r = {"url": u, "error": str(ex)}
    out.append(r); print(u, r.get("title", r.get("error")))
Path("data/raw/six/probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
