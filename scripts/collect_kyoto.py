"""京都府の空き家バンクを探して集める（GitHub Actions で実行）。

1) 京都市「北部山間地域の空き家情報」のPDF（最新）を落とし、文字と画像を取り出す。
2) 府内の市町村サイトから「空き家バンク」へのリンクをたどり、ページを保存する（下調べ用）。
出力は data/raw/kyoto/ 。
"""
from __future__ import annotations
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "kyoto"
UA = {"User-Agent": "Mozilla/5.0 (compatible; kominkacho-site-builder/1.0)"}

KYOTO_CITY_PAGES = ["https://www.city.kyoto.lg.jp/bunshi/page/0000341029.html"]
KYOTO_CITY_PDFS = ["https://www.city.kyoto.lg.jp/bunshi/cmsfiles/contents/0000341/341029/akiya_0916.pdf",
                   "https://www.city.kyoto.lg.jp/bunshi/cmsfiles/contents/0000341/341029/akiya_R80612.pdf"]

SEEDS = {
    "南丹市": "https://www.city.nantan.kyoto.jp/",
    "綾部市": "https://www.city.ayabe.lg.jp/",
    "福知山市": "https://www.city.fukuchiyama.lg.jp/",
    "京丹後市": "https://www.city.kyotango.lg.jp/",
    "舞鶴市": "https://www.city.maizuru.kyoto.jp/",
    "宮津市": "https://www.city.miyazu.kyoto.jp/",
    "亀岡市": "https://www.city.kameoka.kyoto.jp/",
    "京丹波町": "https://www.town.kyotamba.kyoto.jp/",
    "与謝野町": "https://www.town.yosano.lg.jp/",
    "伊根町": "https://www.town.ine.kyoto.jp/",
    "和束町": "https://www.town.wazuka.lg.jp/",
    "南山城村": "https://www.vill.minamiyamashiro.lg.jp/",
    "笠置町": "https://www.town.kasagi.lg.jp/",
    "井手町": "https://www.town.ide.kyoto.jp/",
    "京都府": "https://www.pref.kyoto.jp/inaka-gu/",
}
KEY = re.compile(r"空き?家.{0,4}(バンク|情報|物件)|定住.{0,6}バンク|移住.{0,4}(住まい|物件)|akiya", re.I)


def get(url, timeout=40):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.geturl(), r.headers.get_content_type()


def save_pdf(url, tag):
    import fitz  # pymupdf
    try:
        b, _, _ = get(url, 90)
    except Exception as ex:
        print("pdf fail", url, ex)
        return
    d = OUT / tag
    (d / "img").mkdir(parents=True, exist_ok=True)
    (d / "src.pdf").write_bytes(b)
    doc = fitz.open(stream=b, filetype="pdf")
    pages = []
    for i, pg in enumerate(doc):
        pages.append({"page": i + 1, "text": pg.get_text("text"),
                      "blocks": [[round(x, 1) for x in bl[:4]] + [bl[4]] for bl in pg.get_text("blocks")]})
        imgs = []
        for j, info in enumerate(pg.get_image_info(xrefs=True)):
            xref = info.get("xref")
            if not xref:
                continue
            try:
                pix = fitz.Pixmap(doc, xref)
                if pix.n - pix.alpha >= 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                if pix.width < 150 or pix.height < 100:
                    continue
                fn = f"p{i + 1:02d}_{j:02d}.jpg"
                pix.save(str(d / "img" / fn), jpg_quality=82)
                imgs.append({"file": fn, "bbox": [round(x, 1) for x in info["bbox"]], "w": pix.width, "h": pix.height})
            except Exception as ex:
                print("img fail", i, j, ex)
        pages[-1]["images"] = imgs
        # 確認用にページ全体も画像に
        pg.get_pixmap(dpi=70).save(str(d / f"page{i + 1:02d}.png"))
    (d / "pages.json").write_text(json.dumps({"url": url, "pages": pages}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("pdf ok", url, len(pages))


def crawl():
    found = {}
    for name, seed in SEEDS.items():
        out = []
        try:
            b, final, _ = get(seed)
        except Exception as ex:
            print("seed fail", name, ex)
            found[name] = {"seed": seed, "error": str(ex)}
            continue
        soup = BeautifulSoup(b, "html.parser")
        links = []
        for a in soup.find_all("a", href=True):
            t = a.get_text(" ", strip=True)
            h = urllib.parse.urljoin(final, a["href"])
            if KEY.search(t) or KEY.search(a["href"]):
                links.append((t, h))
        # 見つからなければサイト内検索ページは無理なので、よくあるパスも試す
        seen = set()
        for t, h in links[:8]:
            if h in seen:
                continue
            seen.add(h)
            try:
                b2, f2, ct = get(h)
            except Exception as ex:
                out.append({"text": t, "url": h, "error": str(ex)})
                continue
            rec = {"text": t, "url": f2, "ct": ct}
            if ct == "text/html":
                s2 = BeautifulSoup(b2, "html.parser")
                rec["title"] = (s2.title.string or "").strip() if s2.title else ""
                rec["body"] = re.sub(r"\s+", " ", s2.get_text(" ", strip=True))[:6000]
                rec["links"] = [(x.get_text(" ", strip=True)[:60], urllib.parse.urljoin(f2, x["href"]))
                                for x in s2.find_all("a", href=True)
                                if KEY.search(x.get_text()) or re.search(r"物件|bukken|\.pdf$", x["href"], re.I)][:80]
            out.append(rec)
            time.sleep(1)
        found[name] = {"seed": final, "pages": out}
        print(name, len(links), "links")
        time.sleep(1)
    (OUT / "crawl.json").write_text(json.dumps(found, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for u in KYOTO_CITY_PAGES:
        try:
            b, f, _ = get(u)
            s = BeautifulSoup(b, "html.parser")
            pdfs = [urllib.parse.urljoin(f, a["href"]) for a in s.find_all("a", href=True) if a["href"].lower().endswith(".pdf")]
            (OUT / "kyoto_city_page.json").write_text(json.dumps({"url": f, "pdfs": pdfs,
                "body": re.sub(r"\s+", " ", s.get_text(" ", strip=True))[:8000]}, ensure_ascii=False, indent=1), encoding="utf-8")
            pdfs = [x.replace("/page/cmsfiles/", "/cmsfiles/") for x in pdfs]
            akiya = [p for p in pdfs if "akiya" in p.lower()]
            if akiya:
                KYOTO_CITY_PDFS.insert(0, akiya[0])
        except Exception as ex:
            print("page fail", u, ex)
    if "--iju" not in __import__("sys").argv:
        save_pdf(KYOTO_CITY_PDFS[0], "kyoto_city")
    iju_bank()


def detail(url):
    b, f, _ = get(url)
    s = BeautifulSoup(b, "html.parser")
    main = s.find("main") or s.find("article") or s.body
    rows = {}
    for tr in main.find_all("tr"):
        th, td = tr.find(["th"]), tr.find("td")
        if th and td:
            rows[th.get_text(" ", strip=True)] = td.get_text(" ", strip=True)
    for dl in main.find_all("dl"):
        for dt in dl.find_all("dt"):
            dd = dt.find_next_sibling("dd")
            if dd:
                rows[dt.get_text(" ", strip=True)] = dd.get_text(" ", strip=True)
    imgs = [urllib.parse.urljoin(f, i.get("src") or i.get("data-src") or "") for i in main.find_all("img")]
    links = [(a.get_text(" ", strip=True)[:60], urllib.parse.urljoin(f, a["href"])) for a in main.find_all("a", href=True)]
    return {"url": f, "title": (s.title.string or "").strip() if s.title else "", "rows": rows,
            "text": re.sub(r"\s+", " ", main.get_text(" ", strip=True))[:6000],
            "imgs": [i for i in imgs if "/uploads/" in i], "links": links[:60]}


def iju_bank():
    """京都府公式移住サイト（京都移住コンシェルジュ）の空家バンクを全件集める"""
    agree = page_rec("https://www.kyoto-iju.jp/akiya_agree/")
    (OUT / "iju_agree.txt").write_text(agree.get("body", ""), encoding="utf-8")
    items, seen = [], set()
    for n in range(1, 80):
        url = "https://www.kyoto-iju.jp/akiya_bank/" + (f"page/{n}/" if n > 1 else "")
        try:
            r = page_rec(url)
        except Exception as ex:
            print("list end", n, ex)
            break
        got = 0
        for t, h in r.get("links", []):
            if re.search(r"/akiya_bank/[^/?]+/$", h) and "/page/" not in h and h not in seen and "所有者希望" in t:
                seen.add(h)
                items.append({"list_text": t, "url": h})
                got += 1
        print("list", n, got)
        if not got:
            break
        time.sleep(1)
    for it in items:
        try:
            it.update(detail(it["url"]))
        except Exception as ex:
            it["error"] = str(ex)
        time.sleep(0.7)
    (OUT / "iju_bank.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    print("iju items", len(items))


def page_rec(url, text=""):
    b, f, ct = get(url)
    rec = {"text": text, "url": f, "ct": ct}
    if ct == "text/html":
        s = BeautifulSoup(b, "html.parser")
        rec["title"] = (s.title.string or "").strip() if s.title else ""
        rec["body"] = re.sub(r"\s+", " ", s.get_text(" ", strip=True))[:8000]
        rec["links"] = [(x.get_text(" ", strip=True)[:60], urllib.parse.urljoin(f, x["href"])) for x in s.find_all("a", href=True)][:300]
    return rec


def iju():
    """府の移住サイトの空家バンク一覧から、各市町村のバンクのページをたどる"""
    top = page_rec("https://www.kyoto-iju.jp/akiya_bank/")
    res = {"top": top, "munis": []}
    seen = set()
    for t, h in top.get("links", []):
        host = urllib.parse.urlparse(h).netloc
        if "kyoto-iju.jp" in host or not h.startswith("http") or h in seen:
            continue
        if any(x in host for x in ("facebook", "twitter", "instagram", "youtube", "line.me", "x.com")):
            continue
        seen.add(h)
        try:
            r = page_rec(h, t)
        except Exception as ex:
            r = {"text": t, "url": h, "error": str(ex)}
        res["munis"].append(r)
        print("iju", t, h, r.get("title", r.get("error", ""))[:40])
        time.sleep(1)
    (OUT / "iju.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
