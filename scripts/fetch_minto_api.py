"""みんと。の物件APIをそのまま保存（Actions）。data/raw/portal/hiroshima_api.json"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get
ids = Path("data/raw/portal/hiroshima_ids.txt").read_text().split()
out = {}
for i in ids:
    try:
        b, f, ct = get(f"https://api.minto-hiroshima.jp/public/vacant-houses/{i}", 40)
        out[i] = json.loads(b)
    except Exception as ex:
        out[i] = {"error": str(ex)}
    time.sleep(0.8)
Path("data/raw/portal/hiroshima_api.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
