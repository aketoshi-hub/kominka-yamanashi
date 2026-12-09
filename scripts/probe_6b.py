import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec
U = ["https://minto-hiroshima.jp/", "https://minto-hiroshima.jp/akiya/", "https://www.hokkaido-akiya.com/", "https://www.okayama-iju.jp/info-municipality/info-municipality.html", "http://bank.osaka-sumai-refo.com/"]
out = []
for u in U:
    try:
        r = page_rec(u); r["body"] = r["body"][:4000]
    except Exception as ex:
        r = {"url": u, "error": str(ex)}
    out.append(r); time.sleep(2)
Path("data/raw/six/probe_b.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
