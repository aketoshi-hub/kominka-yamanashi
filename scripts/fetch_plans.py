"""元の掲載（PDF・物件ページ）から間取図を探して取り込む（GitHub Actions で実行）。

PDF：「間取」「平面図」などの文字があるページを丸ごと画像にする（図面は線画なので画像抜き出しでは拾えない）。
物件ページ：リンクされたPDF、alt やファイル名に間取・plan などがある画像、まだ取り込んでいない画像を調べる。
確定分は site/static/photos/{id}/plan-N.jpg、判断が要るものは data/raw/plans/review/ に置き、
人が目で確かめるための一覧画像を data/raw/plans/sheets/ に作る。結果は data/raw/plans/report.json。
"""
import io, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path
from urllib.parse import urljoin
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PH = ROOT / "site" / "static" / "photos"
RAW = ROOT / "data" / "raw" / "plans"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
PLAN_TXT = re.compile(r"間\s*取\s*図|間\s*取\s*り\s*図|平\s*面\s*図|見\s*取\s*図|配\s*置\s*図|間\s*取")
PLAN_HINT = re.compile(r"間取|平面|図面|madori|floor|plan|layout|zumen|heimen", re.I)
SKIP_IMG = re.compile(r"logo|icon|banner|btn|button|arrow|sns|line|twitter|facebook|insta|footer|header|spacer|pagetop|map_|qr", re.I)


def get(url):
    req = urllib.request.Request(url, headers=UA)
    for n in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError:
            raise
        except Exception:
            if n == 2:
                raise
            time.sleep(5)


def save(im, path, maxw=1800):
    im = im.convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=82, optimize=True, progressive=True)
    return im.size


def whiteness(im):
    s = im.convert("L").resize((64, 64))
    return sum(1 for px in s.getdata() if px > 225) / 4096


def pdf_pages(key, data, tag, out):
    """PDFの間取ページを画像に。見つからなければ全ページを確認用に。"""
    import fitz
    doc = fitz.open(stream=data, filetype="pdf")
    hits, texts = [], []
    for i, page in enumerate(doc):
        t = page.get_text()
        texts.append(len(t.strip()))
        if PLAN_TXT.search(t):
            hits.append(i)
    rec = {"pages": len(doc), "hit_pages": [h + 1 for h in hits], "text_chars": texts}
    extra = [i for i in range(min(len(doc), 8)) if i not in hits] if len(hits) <= 1 else []
    for i in (hits + extra)[:8]:
        pix = doc[i].get_pixmap(dpi=170)
        im = Image.open(io.BytesIO(pix.tobytes("png")))
        name = f"{tag}-p{i + 1}.jpg"
        if i in hits:
            out["plans"].append({"tmp": str(RAW / "review" / key / name), "page": i + 1, "src": tag, "how": "pdf-text"})
        else:
            out["cands"].append({"tmp": str(RAW / "review" / key / name), "page": i + 1, "src": tag, "how": "pdf-page"})
        save(im, RAW / "review" / key / name)
    return rec


def from_html(key, url, known, out):
    from bs4 import BeautifulSoup
    data, ctype = get(url)
    soup = BeautifulSoup(data, "html.parser")
    for t in soup(["header", "footer", "nav", "script", "style"]):
        t.decompose()
    pdfs, imgs = [], []
    for a in soup.find_all("a", href=True):
        h = urljoin(url, a["href"])
        txt = a.get_text(" ", strip=True)
        if h.lower().split("?")[0].endswith(".pdf"):
            pdfs.append((h, txt))
        elif re.search(r"\.(jpe?g|png|gif|webp)(\?|$)", h, re.I):
            imgs.append((h, txt))
    for im in soup.find_all("img"):
        s = im.get("data-src") or im.get("data-lazy-src") or im.get("src") or ""
        if not s or s.startswith("data:"):
            continue
        imgs.append((urljoin(url, s), im.get("alt", "") or im.get("title", "")))
    seen, uniq = set(), []
    for u, t in imgs:
        base = re.sub(r"[-_](thumb|\d+x\d+|s|m)(?=\.\w+$)", "", u.split("?")[0])
        if base in seen or SKIP_IMG.search(u.rsplit("/", 1)[-1]):
            continue
        seen.add(base)
        uniq.append((u, t))
    out["html"] = {"pdfs": pdfs[:20], "imgs": [[u, t] for u, t in uniq[:80]]}
    out["pdf"] = []
    for h, txt in pdfs[:6]:
        try:
            d, _ = get(h)
            out["pdf"].append({"url": h, "text": txt, **pdf_pages(key, d, f"pdf{len(out['pdf']) + 1}", out)})
        except Exception as ex:
            out["pdf"].append({"url": h, "text": txt, "error": str(ex)})
        time.sleep(1)
    n = 0
    for u, t in uniq[:60]:
        hinted = bool(PLAN_HINT.search(t) or PLAN_HINT.search(u.rsplit("/", 1)[-1]))
        if u in known and not hinted:
            continue
        try:
            d, _ = get(u)
            im = Image.open(io.BytesIO(d))
            if im.width < 300 or im.height < 200:
                continue
            w = whiteness(im)
            if hinted or w > 0.45:
                n += 1
                name = f"img{n}.jpg"
                save(im, RAW / "review" / key / name)
                (out["plans"] if hinted else out["cands"]).append({"tmp": str(RAW / "review" / key / name), "url": u, "alt": t, "white": round(w, 2), "how": "img-hint" if hinted else "img-white"})
        except Exception as ex:
            print("skip", u, ex, file=sys.stderr)
        time.sleep(0.5)


def sheet(entries, path):
    """確認用の一覧画像：1行1物件、確定（緑）と候補（橙）を並べる。"""
    rows = []
    for key, items in entries:
        ims = []
        for it in items[:6]:
            try:
                im = Image.open(it["tmp"]).convert("RGB")
                im.thumbnail((420, 420))
                ims.append((im, it))
            except Exception:
                pass
        rows.append((key, ims))
    H = 460
    W = 30 + 430 * 6
    canvas = Image.new("RGB", (W, H * len(rows) + 10), "white")
    dr = ImageDraw.Draw(canvas)
    for r, (key, ims) in enumerate(rows):
        y = r * H + 5
        dr.text((8, y + 2), key, fill="black")
        for c, (im, it) in enumerate(ims):
            x = 10 + c * 430
            canvas.paste(im, (x, y + 22))
            col = (0, 150, 0) if it["kind"] == "plan" else (230, 120, 0)
            dr.rectangle([x - 2, y + 20, x + im.width + 1, y + 23 + im.height], outline=col, width=3)
            dr.text((x + 4, y + 24), f"{c + 1} {it.get('src', '')}{' p' + str(it['page']) if it.get('page') else ''} {it['how']}", fill=col)
        dr.line([0, y + H - 4, W, y + H - 4], fill=(200, 200, 200))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, "JPEG", quality=70)


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    only = None if arg in ("", "all", "-x") else set(arg.split(","))
    props = json.load(open(ROOT / "data" / "properties.json", encoding="utf-8"))
    src = json.load(open(ROOT / "data" / "photo_sources.json", encoding="utf-8"))["props"]
    rp = RAW / "report.json"
    report = json.load(open(rp, encoding="utf-8")) if rp.exists() and only else {}
    for p in props:
        key = p["id"]
        if only and key not in only:
            continue
        s = src.get(key, {})
        known = {i["url"] for i in s.get("images", [])}
        out = {"plans": [], "cands": []}
        try:
            if s.get("pdf") or s.get("plan_pdf"):
                u = s.get("pdf") or s["plan_pdf"]
                d, _ = get(u)
                out["pdf"] = [{"url": u, **pdf_pages(key, d, "pdf1", out)}]
            urls = [u for u in [p.get("url"), s.get("credit_url")] if u and not u.lower().endswith(".pdf")]
            if urls and not s.get("pdf") and not s.get("plan_pdf"):
                from_html(key, urls[0], known, out)
        except Exception as ex:
            out["error"] = str(ex)
        report[key] = out
        print(key, "plans", len(out["plans"]), "cands", len(out["cands"]), out.get("error", ""))
        time.sleep(1)
    rp.parent.mkdir(parents=True, exist_ok=True)
    json.dump(report, open(rp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    entries = []
    for key, out in report.items():
        items = [dict(it, kind="plan") for it in out["plans"]] + [dict(it, kind="cand") for it in out["cands"]]
        entries.append((key, items))
    for i in range(0, len(entries), 6):
        sheet(entries[i:i + 6], RAW / "sheets" / f"{i // 6 + 1:02d}.jpg")


if __name__ == "__main__":
    main()
