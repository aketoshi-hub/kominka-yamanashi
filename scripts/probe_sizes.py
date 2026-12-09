"""画像の大きさを確かめる（Actions、ログに出すだけ）。引数: photo_sources の物件IDカンマ区切り"""
import io, json, sys, urllib.request
from pathlib import Path
from PIL import Image
src = json.load(open(Path(__file__).resolve().parent.parent / "data" / "photo_sources.json", encoding="utf-8"))["props"]
for k in sys.argv[1].split(","):
    for im in src[k]["images"]:
        try:
            b = urllib.request.urlopen(urllib.request.Request(im["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
            print(k, im["url"][-30:], Image.open(io.BytesIO(b)).size, len(b))
        except Exception as ex:
            print(k, im["url"][-30:], "ERR", ex)
