"""府県の空き家バンクのポータルから古い家を集める（Actions）。data/raw/portal/{pref}.json
hiroshima: ひろしま空き家バンク みんと。 / hokkaido: 北海道空き家情報バンク / osaka: 大阪版・空家バンク / okayama: 県移住サイトの市町村ページ→各バンク"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "portal"
OLD = 1955


import http.cookiejar, urllib.request
_JAR = http.cookiejar.CookieJar()
_OP = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_JAR))
_OP.addheaders = [("User-Agent", "Mozilla/5.0 (compatible; kominkacho-site-builder/1.0)")]


def soup(u):
    time.sleep(0.8)
    try:
        b, f, ct = get(u, 60)
    except Exception:
        with _OP.open(u, timeout=60) as r:
            b, f = r.read(), r.geturl()
    return BeautifulSoup(b, "lxml"), f


def T(x):
    return re.sub(r"\s+", " ", x.get_text(" ", strip=True))


def yr(t):
    m = re.search(r"(1[89]\d\d|20[0-2]\d)年", t or "")
    if m:
        return int(m.group(1))
    m = re.search(r"(明治|大正|昭和)\s*(\d+|元)年", t or "")
    if m:
        n = 1 if m.group(2) == "元" else int(m.group(2))
        return {"明治": 1867, "大正": 1911, "昭和": 1925}[m.group(1)] + n
    return None


def page_detail(u):
    s, f = soup(u)
    rows = {}
    for th in s.find_all(["th", "dt"]):
        v = th.find_next_sibling(["td", "dd"])
        if v:
            k = T(th)[:30]
            if k and k not in rows:
                rows[k] = T(v)[:1500]
    imgs = []
    for im in s.find_all("img"):
        src = im.get("data-src") or im.get("src") or ""
        if not src or src.endswith(".svg") or "logo" in src or "icon" in src:
            continue
        src = urllib.parse.urljoin(f, src)
        if src not in [x[1] for x in imgs]:
            imgs.append([im.get("alt", ""), src])
    pdfs = [[T(a)[:60], urllib.parse.urljoin(f, a["href"])] for a in s.find_all("a", href=True) if a["href"].lower().endswith(".pdf")]
    return {"url": f, "title": T(s.title) if s.title else "", "rows": rows, "images": imgs[:60], "pdfs": pdfs[:20], "text": T(s)[:7000]}


def hiroshima():
    seen, cards = set(), []
    for page in range(1, 40):
        s, f = soup(f"https://minto-hiroshima.jp/akiya/?page={page}")
        new = 0
        for a in s.find_all("a", href=re.compile(r"/akiya/details/\?id=")):
            h = urllib.parse.urljoin(f, a["href"]).split("&")[0]
            if h in seen:
                continue
            seen.add(h); new += 1
            cards.append({"url": h, "card": T(a)[:400]})
        print("hiroshima page", page, new, flush=True)
        if not new:
            break
    out = {"cards": cards, "details": []}
    for c in cards:
        y = yr(c["card"])
        if y and y > OLD:
            continue
        if not y and "古民家" not in c["card"]:
            # 築年が「-」のものは詳細で確かめる
            pass
        try:
            d = page_detail(c["url"])
        except Exception as ex:
            print("fail", c["url"], ex); continue
        d["card"] = c["card"]
        y2 = yr(" ".join(v for k, v in d["rows"].items() if "築" in k or "建築" in k)) or y
        if y2 and y2 > OLD:
            continue
        out["details"].append(d)
        print("hiroshima", y2, c["card"][:60], flush=True)
    return out


def hokkaido():
    seen, cards = set(), []
    for page in range(1, 60):
        if page == 1:
            soup("https://www.hokkaido-akiya.com/")
        u = "https://www.hokkaido-akiya.com/table?mode=reset" if page == 1 else f"https://www.hokkaido-akiya.com/table?page={page}"
        try:
            with _OP.open(u, timeout=60) as r:
                s, f = BeautifulSoup(r.read(), "lxml"), r.geturl()
            time.sleep(0.8)
        except Exception as ex:
            print("hokkaido list fail", u, ex)
            if page == 1:
                (OUT / "hokkaido_top.html").write_text(str(soup("https://www.hokkaido-akiya.com/")[0]), encoding="utf-8")
            break
        new = 0
        for a in s.find_all("a", href=re.compile(r"detail\?id=\d+")):
            h = urllib.parse.urljoin(f, a["href"])
            if h in seen:
                continue
            seen.add(h); new += 1
            row = a
            for _ in range(5):
                if row.parent is None:
                    break
                row = row.parent
                if row.name in ("tr", "li") or len(T(row)) > 60:
                    break
            cards.append({"url": h, "card": T(row)[:400]})
        print("hokkaido page", page, new, flush=True)
        if not new:
            break
    out = {"cards": cards, "details": []}
    for c in cards:
        y = yr(c["card"])
        if (y and y > OLD) or "空き地" in c["card"]:
            continue
        try:
            d = page_detail(c["url"])
        except Exception as ex:
            print("fail", c["url"], ex); continue
        y2 = yr(" ".join(v for k, v in d["rows"].items() if "築" in k or "建築" in k)) or y
        if y2 and y2 > OLD or (not y2 and "空き地" in d["title"]):
            continue
        d["card"] = c["card"]
        out["details"].append(d)
        print("hokkaido", y2, c["card"][:60], flush=True)
    return out


def osaka():
    s, f = soup("http://bank.osaka-sumai-refo.com/akiya/")
    munis = sorted({urllib.parse.urljoin(f, a["href"]) for a in s.find_all("a", href=re.compile(r"/akiya/[a-z]+/?$")) if "ouchi" not in a["href"]})
    out = {"munis": munis, "details": []}
    seen = set()
    for m in munis:
        try:
            s2, f2 = soup(m)
        except Exception as ex:
            print("fail", m, ex); continue
        for a in s2.find_all("a", href=True):
            h = urllib.parse.urljoin(f2, a["href"]).split("#")[0]
            if h in seen or h.rstrip("/") == m.rstrip("/") or not re.search(r"/akiya/[a-z]+/.+", h):
                continue
            seen.add(h)
            try:
                d = page_detail(h)
            except Exception as ex:
                print("fail", h, ex); continue
            d["muni_url"] = m
            out["details"].append(d)
            print("osaka", m.split("/")[-2], d["title"][:50], flush=True)
    return out


def okayama():
    s, f = soup("https://www.okayama-iju.jp/info-municipality/info-municipality.html")
    munis = sorted({urllib.parse.urljoin(f, a["href"]) for a in s.find_all("a", href=re.compile(r"\d\d[a-z]+\.html$"))})
    out = {"munis": []}
    for m in munis:
        try:
            s2, f2 = soup(m)
        except Exception as ex:
            out["munis"].append({"url": m, "error": str(ex)}); continue
        rec = {"url": m, "title": T(s2.title) if s2.title else "", "akiya": []}
        for a in s2.find_all("a", href=True):
            t, h = T(a), urllib.parse.urljoin(f2, a["href"])
            if re.search(r"空き?家|空家|バンク|住まい", t) and h.startswith("http") and "okayama-iju" not in h:
                try:
                    if h.lower().endswith(".pdf"):
                        rec["akiya"].append({"text": t, "url": h, "ct": "pdf"}); continue
                    s3, f3 = soup(h)
                    links = [[T(x)[:60], urllib.parse.urljoin(f3, x["href"])] for x in s3.find_all("a", href=True)]
                    rec["akiya"].append({"text": t, "url": f3, "title": T(s3.title) if s3.title else "", "body": T(s3)[:5000],
                                         "links": [l for l in links if re.search(r"物件|空き?家|No|番号|一覧|\.pdf", l[0] + l[1])][:200]})
                    print("okayama", rec["title"][:10], t[:20], f3[:80], flush=True)
                except Exception as ex:
                    rec["akiya"].append({"text": t, "url": h, "error": str(ex)})
        out["munis"].append(rec)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for p in sys.argv[1].split(","):
        try:
            res = globals()[p]()
        except Exception as ex:
            res = {"error": str(ex)}
            print(p, "error", ex)
        (OUT / f"{p}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
