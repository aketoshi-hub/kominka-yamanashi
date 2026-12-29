"""画像を1枚取り込んで JPEG にする（Actions）。 fetch_url <保存名> <URL> → data/raw/reno/<保存名>.jpg"""
import io, os, sys, urllib.request
from PIL import Image
os.makedirs("data/raw/reno", exist_ok=True)
b = urllib.request.urlopen(urllib.request.Request(sys.argv[2], headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
im = Image.open(io.BytesIO(b)).convert("RGB")
im.save(f"data/raw/reno/{sys.argv[1]}.jpg", quality=88)
print(im.size)
