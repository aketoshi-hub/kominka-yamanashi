"""data/photo_sources.json の写真を取り込み、site/static/photos/ と data/photos.json を作る（GitHub Actions で実行）。
北杜市は _thumb を外した原寸を先に試す。県の物件資料はPDFから画像を抜き出す。
"""
import io, json, sys, time, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "static" / "photos"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}


def get(url):
    url = urllib.parse.quote(url, safe=":/?&=%#~+,;@!$'()*[]")  # 日本語のファイル名（南房総市など）
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(data, path, maxw=1400, small_ok=False):
    im = Image.open(io.BytesIO(data))
    im = im.convert("RGB")
    if (im.width < 240 or im.height < 160) and not (small_ok and min(im.size) >= 150):
        return None
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=80, optimize=True, progressive=True)
    return im.size


def is_plan(path):
    from PIL import ImageStat
    im = Image.open(path).convert("RGB").resize((64, 64))
    st = ImageStat.Stat(im)
    white = sum(1 for px in im.getdata() if min(px) > 230) / 4096
    return white > 0.6


def fetch_list(key, images):
    out = []
    for i, img in enumerate(images, 1):
        urls = list(img.get("try", [])) + [img["url"]]  # try: 先に試す大きい画像の候補
        if "_thumb." in img["url"]:
            urls.insert(0, img["url"].replace("_thumb.", "."))
        for u in urls:
            try:
                size = save(get(u), OUT / key / f"{i:02d}.jpg", small_ok=bool(img.get("plan")))  # 間取り図は元が小さくても載せる
                if size:
                    out.append({"file": f"photos/{key}/{i:02d}.jpg", "caption": img.get("caption", ""), "plan": bool(img.get("plan")) or is_plan(OUT / key / f"{i:02d}.jpg"), "w": size[0], "h": size[1]})
                    break
            except Exception as ex:
                print("skip", u, ex, file=sys.stderr)
        time.sleep(1)
    return out


def fetch_pdf(key, url, limit=14, mn=(400, 280)):
    import fitz
    doc = fitz.open(stream=get(url), filetype="pdf")
    out, seen, n = [], set(), 0
    for page in doc:
        for x in page.get_images(full=True):
            xref = x[0]
            if xref in seen:
                continue
            seen.add(xref)
            try:
                pix = fitz.Pixmap(doc, xref)
                if pix.n - pix.alpha >= 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                if pix.width < mn[0] or pix.height < mn[1]:  # 太良町のPDFは写真が小さいので pdf_min で下げる
                    continue
                if pix.width > pix.height * 4 or pix.height > pix.width * 4:  # 五所川原圏域のPDFは地図・間取りを細い帯に割って入れている。帯は写真でないので外す
                    continue
                n += 1
                size = save(pix.tobytes("png"), OUT / key / f"{n:02d}.jpg")
                if size:
                    out.append({"file": f"photos/{key}/{n:02d}.jpg", "caption": "", "plan": is_plan(OUT / key / f"{n:02d}.jpg"), "w": size[0], "h": size[1]})
            except Exception as ex:
                print("skip pdf img", key, ex, file=sys.stderr)
            if len(out) >= limit:
                return out
    return out


def fetch_pdf_rects(key, url, pages, start=0, limit=14):
    """写真を細い帯に割って入れているPDF（五所川原圏域空き家バンク）向け。ページ上の画像の置き場所を、接する帯どうしでまとめて1枚の写真の枠にし、その枠を描いて写真にする。"""
    import fitz
    out, n = [], start
    doc = fitz.open(stream=get(url), filetype="pdf")
    for i in pages:
        if i >= len(doc):
            continue
        page = doc[i]
        rects = [fitz.Rect(x["bbox"]) for x in page.get_image_info() if fitz.Rect(x["bbox"]).width > 2 and fitz.Rect(x["bbox"]).height > 0.5]
        merged = True
        while merged:
            merged = False
            for a in range(len(rects)):
                for b in range(a + 1, len(rects)):
                    ra, rb = rects[a], rects[b]
                    if ra.x0 - 2 <= rb.x1 and rb.x0 - 2 <= ra.x1 and ra.y0 - 2 <= rb.y1 and rb.y0 - 2 <= ra.y1:
                        rects[a] = ra | rb
                        del rects[b]
                        merged = True
                        break
                if merged:
                    break
        rects = [r for r in rects if r.width >= 80 and r.height >= 50 and r.width < r.height * 4 and r.height < r.width * 4]
        rects.sort(key=lambda r: (round(r.y0 / 20), r.x0))
        for r in rects:
            n += 1
            pix = page.get_pixmap(dpi=200, clip=r)
            size = save(pix.tobytes("png"), OUT / key / f"{n:02d}.jpg")
            if size:
                out.append({"file": f"photos/{key}/{n:02d}.jpg", "caption": "", "plan": False, "w": size[0], "h": size[1]})
            if len(out) >= limit:
                return out
    return out


def fetch_plan_pages(key, urls, start, nums=None, clip=None):
    """間取り図だけのPDF（長南町の「物件間取り」など）を、ページごと画像にして間取り図として足す。
    clip=[x0, y0, x1, y1]（ページの幅・高さに対する割合）を渡すと、資料ページの中の間取り図の部分だけを切り出す。"""
    import fitz
    out, n = [], start
    for u in urls:
        try:
            doc = fitz.open(stream=get(u), filetype="pdf")
            for page in ([doc[i] for i in nums if i < len(doc)] if nums else list(doc)[:4]):
                n += 1
                if clip:
                    r = page.rect
                    rc = fitz.Rect(r.x0 + r.width * clip[0], r.y0 + r.height * clip[1], r.x0 + r.width * clip[2], r.y0 + r.height * clip[3])
                    pix = page.get_pixmap(dpi=220, clip=rc)
                else:
                    pix = page.get_pixmap(dpi=150)
                size = save(pix.tobytes("png"), OUT / key / f"{n:02d}.jpg", small_ok=True)
                if size:
                    out.append({"file": f"photos/{key}/{n:02d}.jpg", "caption": "間取り図（元の掲載のPDF）", "plan": True, "w": size[0], "h": size[1]})
        except Exception as ex:
            print("skip plan pdf", key, u, ex, file=sys.stderr)
    return out


def main():
    src = json.load(open(ROOT / "data" / "photo_sources.json", encoding="utf-8"))
    res = {"site": {"credit": src["site"]["credit"], "credit_url": src["site"]["credit_url"], "images": fetch_list("_site", src["site"]["images"])}, "props": {}}
    prev = json.load(open(ROOT / "data" / "photos.json", encoding="utf-8")).get("props", {}) if (ROOT / "data" / "photos.json").exists() else {}
    for key, s in src["props"].items():
        old = prev.get(key)
        if old and old.get("images") and all((ROOT / "site" / "static" / im["file"]).exists() for im in old["images"]):
            res["props"][key] = old
            continue
        try:
            imgs = fetch_pdf(key, s["pdf"], mn=tuple(s.get("pdf_min", (400, 280)))) if s.get("pdf") else fetch_list(key, s["images"])
            if s.get("pdf_rect_pages"):
                imgs += fetch_pdf_rects(key, s["pdf"], s["pdf_rect_pages"], start=len(imgs))
            if s.get("plan_pages"):
                imgs += fetch_plan_pages(key, s["plan_pages"], 50, s.get("plan_page_nums"), s.get("plan_clip"))
        except Exception as ex:
            print("fail", key, ex, file=sys.stderr)
            imgs = []
        res["props"][key] = {"credit": s["credit"], "credit_url": s["credit_url"], "images": imgs}
        print(key, len(imgs))
    json.dump(res, open(ROOT / "data" / "photos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
