import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get
for n, u in [("robots.txt", "https://www.homes.co.jp/robots.txt"), ("d51237.html", "https://www.homes.co.jp/akiyabank/b-51237/"), ("p5.html", "https://www.homes.co.jp/akiyabank/chugoku/okayama?page=5")]:
    b, f, ct = get(u, 40); Path("data/raw/homes/" + n).write_bytes(b); time.sleep(5)
