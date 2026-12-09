import sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get
out = {}
for u in ["https://www.homes.co.jp/robots.txt", "https://www.homes.co.jp/akiyabank/b-51237/", "https://www.homes.co.jp/akiyabank/chugoku/okayama?page=5"]:
    try:
        b, f, ct = get(u, 40); out[u] = {"len": len(b), "ct": ct, "head": b[:3000].decode("utf-8", "replace")}
    except Exception as ex:
        out[u] = {"error": str(ex)}
    time.sleep(5)
Path("data/raw/homes/probe.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
