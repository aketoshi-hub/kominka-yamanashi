"""市町村の空き家バンクを入口URLからたどって集める（Actions）。
引数: data/raw/seeds/{名}.txt の名（カンマ区切り）。出力 data/raw/seeds/{名}.json
各ページの本文・画像・PDF（PDFは文字も）を残す。人が見て古民家を選ぶための材料。"""
from __future__ import annotations
import http.cookiejar, io, json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent / "data" / "raw" / "seeds"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
AK = re.compile(r"空き?家|空家|バンク|akiya|bank|住まい|住宅情報|移住|定住|iju|teiju|物件|house|bukken", re.I)
ITEM = re.compile(r"物件|No\.?\s*\d|番号|詳細|一覧|売買|賃貸|detail|bukken|property|house|item|\?id=|/\d{2,}|\.pdf$|次|page", re.I)
SKIP = ("facebook", "twitter", "instagram", "youtube", "line.me", "x.com", "google.", "homes.co.jp", "athome.co", "suumo", "mailto:", "tel:")
CJ = http.cookiejar.CookieJar()
OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))


def get(u, timeout=30):
    r = OP.open(urllib.request.Request(u, headers={"User-Agent": UA, "Accept-Language": "ja"}), timeout=timeout)
    return r.read(), r.geturl(), (r.headers.get("Content-Type") or "").split(";")[0]


def page(u):
    b, f, ct = get(u)
    if "pdf" in ct or f.lower().endswith(".pdf"):
        try:
            import fitz
            d = fitz.open(stream=b, filetype="pdf")
            return {"url": f, "ct": "pdf", "pages": len(d), "body": " ".join(p.get_text() for p in d)[:6000]}, []
        except Exception as ex:
            return {"url": f, "ct": "pdf", "error": str(ex)}, []
    if "html" not in ct:
        return {"url": f, "ct": ct}, []
    s = BeautifulSoup(b, "lxml")
    for x in s(["script", "style", "noscript"]):
        x.decompose()
    links = [(a.get_text(" ", strip=True)[:60], urllib.parse.urljoin(f, a["href"]).split("#")[0]) for a in s.find_all("a", href=True)]
    imgs = [urllib.parse.urljoin(f, i.get("src") or i.get("data-src") or "") for i in s.find_all("img")]
    rec = {"url": f, "ct": "html", "title": (s.title.get_text(strip=True) if s.title else ""),
           "body": re.sub(r"\s+", " ", s.get_text(" ", strip=True))[:6000],
           "imgs": [i for i in imgs if i.startswith("http") and not re.search(r"logo|icon|btn|banner|common|spacer", i, re.I)][:60],
           "pdfs": [[t, h] for t, h in links if h.lower().endswith(".pdf")][:80]}
    return rec, links


def crawl(seed, cap=90):
    host0 = urllib.parse.urlparse(seed).netloc
    q, seen, out = [(seed, "", 0)], {seed}, []
    while q and len(out) < cap:
        u, t, d = q.pop(0)
        try:
            rec, links = page(u)
        except Exception as ex:
            out.append({"url": u, "text": t, "depth": d, "error": str(ex)[:200]}); continue
        finally:
            time.sleep(0.6)
        rec["text"], rec["depth"] = t, d
        out.append(rec)
        print(len(out), d, rec.get("ct"), u[:100], flush=True)
        if d >= 3:
            continue
        for t2, h in links:
            if h in seen or not h.startswith("http") or any(s in h for s in SKIP):
                continue
            host = urllib.parse.urlparse(h).netloc
            same = host == host0 or host == urllib.parse.urlparse(rec["url"]).netloc
            ok = (d == 0 and (AK.search(t2 + h))) or (d >= 1 and same and ITEM.search(t2 + h)) or (d >= 1 and not same and re.search(r"空き?家|バンク|akiya", t2 + h, re.I))
            if not ok:
                continue
            if h.lower().endswith(".pdf") and not re.search(r"物件|No|番号|\d", t2 + h):
                continue
            seen.add(h)
            q.append((h, t2, d + 1))
    return out


def main():
    for name in sys.argv[1].split(","):
        seeds = [l.strip() for l in (ROOT / f"{name}.txt").read_text().splitlines() if l.strip()]
        res = {}
        for s in seeds:
            res[s] = crawl(s, cap=8 if "detail?id=" in s else 90)
        (ROOT / f"{name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
