"""確認用：取得済みページの画像を番号付きの一覧画像にする（data/raw/preview/{bank}_{id}.jpg）"""
import json, sys, io, re, urllib.request
from PIL import Image, ImageDraw
import fitz, os
os.makedirs("data/raw/preview", exist_ok=True)
bank, ids = sys.argv[1], sys.argv[2].split(",")
d = json.load(open(f"data/raw/banks/{bank}.json"))

LOG = open(f"data/raw/preview/{bank}.txt", "a")
UA = {"User-Agent": "Mozilla/5.0"}
FILT = sys.argv[3] if len(sys.argv) > 3 else ""
for det in d["details"]:
    key = next((i for i in ids if re.search(r"(/|=)" + re.escape(i) + r"(/|\.pdf)?/?(\?[^/]*)?$", det["url"]) or (not re.search(r"\d$", i) and det["url"].endswith(i))), None)
    if not key: continue
    urls = [det["url"]] if det["url"].lower().endswith(".pdf") or det.get("ct") == "pdf" else []
    for u in det.get("imgs", []) + det.get("links", []) + det.get("pdfs", []):
        u = u if isinstance(u, str) else (u[1] if isinstance(u, list) else u.get("url", ""))
        if FILT and not re.search(FILT, u): continue
        if u and u not in urls and "noimg" not in u and "menu_i_" not in u and "150x150" not in u: urls.append(u)
    thumbs = []
    for u in urls:
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
            if u.lower().endswith(".pdf") or b[:4] == b"%PDF":
                doc = fitz.open(stream=b, filetype="pdf")
                for pg in doc:
                    im = Image.open(io.BytesIO(pg.get_pixmap(dpi=60).tobytes("png"))).convert("RGB"); thumbs.append((u+"#p", im))
            else:
                im = Image.open(io.BytesIO(b)).convert("RGB"); thumbs.append((u, im))
        except Exception as e:
            print("NG", u, e, file=LOG)
    if not thumbs: continue
    W = 360; cols = 4; rows = (len(thumbs)+cols-1)//cols
    sheet = Image.new("RGB", (W*cols, 300*rows), "white"); dr = ImageDraw.Draw(sheet)
    for i, (u, im) in enumerate(thumbs):
        print(re.sub(r"\W", "_", key), i, im.size, u, file=LOG)
        im.thumbnail((W-10, 270)); x, y = (i%cols)*W, (i//cols)*300
        sheet.paste(im, (x+5, y+25)); dr.text((x+5, y+5), f"{i} {im.size}", fill="red")
    sheet.save(f"data/raw/preview/{bank}_{re.sub(r"\W", "_", key)}.jpg", quality=70)
