"""東京都の空き家バンクを探す（GitHub Actions で実行、下調べ用）。出力は data/raw/tokyo/crawl.json"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get, page_rec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw" / "tokyo"
SEEDS = {
    "奥多摩町": "https://www.town.okutama.tokyo.jp/",
    "檜原村": "https://www.vill.hinohara.tokyo.jp/",
    "青梅市": "https://www.city.ome.tokyo.jp/",
    "あきる野市": "https://www.city.akiruno.tokyo.jp/",
    "日の出町": "https://www.town.hinode.tokyo.jp/",
    "八王子市": "https://www.city.hachioji.tokyo.jp/",
    "瑞穂町": "https://www.town.mizuho.tokyo.jp/",
    "大島町": "https://www.town.oshima.tokyo.jp/",
    "八丈町": "https://www.town.hachijo.tokyo.jp/",
    "新島村": "https://www.niijima.com/",
    "三宅村": "https://www.vill.miyake.tokyo.jp/",
    "東京都": "https://www.juutakuseisaku.metro.tokyo.lg.jp/",
}
KEY = re.compile(r"空き?家.{0,6}(バンク|情報|物件)|定住.{0,6}(住宅|バンク)|移住.{0,6}(住まい|物件|住宅)|akiya", re.I)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    for name, seed in SEEDS.items():
        try:
            top = page_rec(seed)
        except Exception as ex:
            res[name] = {"seed": seed, "error": str(ex)}
            print("fail", name, ex)
            continue
        cand = []
        for t, h in top.get("links", []):
            if (KEY.search(t) or KEY.search(h)) and h not in [c[1] for c in cand]:
                cand.append((t, h))
        pages = []
        for t, h in cand[:6]:
            try:
                r = page_rec(h, t)
            except Exception as ex:
                r = {"text": t, "url": h, "error": str(ex)}
            pages.append(r)
            # 2段目：ページ内の空き家リンク
            for t2, h2 in [l for l in r.get("links", []) if KEY.search(l[0]) or re.search(r"bukken|物件", l[0])][:6]:
                if h2 in [p["url"] for p in pages]:
                    continue
                try:
                    pages.append(page_rec(h2, t2))
                except Exception as ex:
                    pages.append({"text": t2, "url": h2, "error": str(ex)})
                time.sleep(0.7)
            time.sleep(1)
        res[name] = {"seed": top["url"], "title": top.get("title"), "nlinks": len(top.get("links", [])), "pages": pages}
        print(name, len(cand), len(pages))
    (OUT / "crawl.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__" and "--stage2" not in sys.argv and "--iju" not in sys.argv:
    main()


def pdf_text(url):
    import fitz
    b, _, _ = get(url, 90)
    doc = fitz.open(stream=b, filetype="pdf")
    return b, doc, "\n".join(pg.get_text("text") for pg in doc)


def stage2():
    """都の区市町村窓口一覧からバンクのURLを拾い、檜原村・新島村などの物件資料を落とす"""
    import fitz
    out = {}
    try:
        _, doc, txt = pdf_text("https://www.juutakuseisaku.metro.tokyo.lg.jp/documents/d/juutakuseisaku/kushityouson_madoguti_250905")
        links = []
        for pg in doc:
            links += [l.get("uri") for l in pg.get_links() if l.get("uri")]
        out["madoguti"] = {"text": txt[:30000], "links": links}
    except Exception as ex:
        out["madoguti"] = {"error": str(ex)}
    for nm, u in [("okutama_sitemap", "https://www.town.okutama.tokyo.jp/sitemap.html"),
                  ("okutama_iju", "https://www.town.okutama.tokyo.jp/kurashi/sumai/index.html"),
                  ("niijima_bank", "https://www.niijima.com/teijyu/index.html"),
                  ("hinohara_list", "https://www.vill.hinohara.tokyo.jp/0000000581.html")]:
        try:
            out[nm] = page_rec(u)
        except Exception as ex:
            out[nm] = {"url": u, "error": str(ex)}
    # 檜原村の物件PDF：文字と画像
    d = OUT / "hinohara"
    d.mkdir(parents=True, exist_ok=True)
    pdfs = [h for t, h in out["hinohara_list"].get("links", []) if h.lower().endswith(".pdf")]
    items = []
    for u in pdfs:
        try:
            b, doc, txt = pdf_text(u)
        except Exception as ex:
            items.append({"url": u, "error": str(ex)})
            continue
        stem = Path(urllib.parse.urlparse(u).path).stem
        (d / f"{stem}.pdf").write_bytes(b)
        doc[0].get_pixmap(dpi=60).save(str(d / f"{stem}_p1.png"))
        imgs = []
        for i, pg in enumerate(doc):
            for j, info in enumerate(pg.get_image_info(xrefs=True)):
                try:
                    pix = fitz.Pixmap(doc, info["xref"])
                    if pix.n - pix.alpha >= 4:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    if pix.width < 200:
                        continue
                    fn = f"{stem}_{i}_{j}.jpg"
                    pix.save(str(d / fn), jpg_quality=82)
                    imgs.append(fn)
                except Exception as ex:
                    print("img", ex)
        items.append({"url": u, "text": txt, "imgs": imgs})
        time.sleep(1)
    out["hinohara_items"] = items
    (OUT / "stage2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("stage2 done", len(items))


if __name__ == "__main__" and "--stage2" in sys.argv:
    stage2()


def stage3():
    """多摩・島しょの空き家バンクの一覧と物件ページ（PDF含む）を集める"""
    seeds = {
        "奥多摩町": "https://www.town.okutama.tokyo.jp/kosodate/index.html",
        "大島町": "https://www.oshima-akiya.jp/",
        "新島村": "https://www.niijima.com/teijyu/bukken.html",
        "あきる野市": "https://www.city.akiruno.tokyo.jp/0000013942.html",
        "青梅市": "https://www.city.ome.tokyo.jp/site/ome-style/1420.html",
        "日の出町": "https://www.town.hinode.tokyo.jp/category/14-10-5-0-0-0-0-0-0-0.html",
        "八王子市": "https://www.city.hachioji.tokyo.jp/kurashi/life/003/001/akiya/p031286.html",
        "神津島村": "https://www.vill.kouzushima.tokyo.jp/",
    }
    out = {}
    for name, u in seeds.items():
        try:
            top = page_rec(u)
        except Exception as ex:
            out[name] = {"url": u, "error": str(ex)}
            continue
        subs = []
        host = urllib.parse.urlparse(top["url"]).netloc
        for t, h in top.get("links", []):
            if len(subs) >= 40:
                break
            if urllib.parse.urlparse(h).netloc != host or h == top["url"]:
                continue
            if re.search(r"物件|空き?家|bukken|akiya|No\.?\d|番号|売買|賃貸|\.pdf$", t + " " + h, re.I):
                try:
                    if h.lower().endswith(".pdf"):
                        _, _, txt = pdf_text(h)
                        subs.append({"text": t, "url": h, "pdf": True, "body": re.sub(r"\s+", " ", txt)[:5000]})
                    else:
                        r = page_rec(h, t)
                        r["links"] = [l for l in r.get("links", []) if re.search(r"物件|bukken|\.pdf$|\.(jpe?g|png)$", l[0] + l[1], re.I)][:60]
                        subs.append(r)
                except Exception as ex:
                    subs.append({"text": t, "url": h, "error": str(ex)})
                time.sleep(0.7)
        top["links"] = top.get("links", [])[:300]
        out[name] = {"top": top, "subs": subs}
        print(name, len(subs))
    (OUT / "stage3.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__" and "--stage3" in sys.argv:
    stage3()


def save_pdf_imgs(u, d):
    import fitz
    b, doc, txt = pdf_text(u)
    stem = Path(urllib.parse.urlparse(u).path).stem
    (d / f"{stem}.pdf").write_bytes(b)
    imgs = []
    for i, pg in enumerate(doc):
        for j, info in enumerate(pg.get_image_info(xrefs=True)):
            try:
                pix = fitz.Pixmap(doc, info["xref"])
                if pix.n - pix.alpha >= 4:
                    pix = fitz.Pixmap(fitz.csRGB, pix)
                if pix.width < 200:
                    continue
                fn = f"{stem}_{i}_{j}.jpg"
                pix.save(str(d / fn), jpg_quality=82)
                imgs.append(fn)
            except Exception as ex:
                print("img", ex)
    return {"url": u, "text": txt, "imgs": imgs}


def stage4():
    """奥多摩町の空家バンク登録物件（一覧→各物件ページ・PDF）"""
    d = OUT / "okutama"
    d.mkdir(parents=True, exist_ok=True)
    top = page_rec("https://www.town.okutama.tokyo.jp/kosodate/ijuteijujoho/3/3804.html")
    items = []
    host = "www.town.okutama.tokyo.jp"
    for t, h in top.get("links", []):
        if urllib.parse.urlparse(h).netloc != host:
            continue
        try:
            if h.lower().endswith(".pdf"):
                items.append({"text": t, **save_pdf_imgs(h, d)})
            elif re.search(r"物件|No|番号|売|貸|空家", t) and "/ijuteijujoho/3/" in h and h != top["url"]:
                r = page_rec(h, t)
                sub = []
                for t2, h2 in r.get("links", []):
                    if h2.lower().endswith(".pdf"):
                        try:
                            sub.append({"text": t2, **save_pdf_imgs(h2, d)})
                        except Exception as ex:
                            sub.append({"url": h2, "error": str(ex)})
                r["pdfs"] = sub
                r["imgs"] = [h2 for t2, h2 in r.get("links", []) if re.search(r"\.(jpe?g|png)$", h2, re.I)]
                items.append(r)
        except Exception as ex:
            items.append({"text": t, "url": h, "error": str(ex)})
        time.sleep(0.7)
    (OUT / "okutama.json").write_text(json.dumps({"top": top, "items": items}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("okutama", len(items))


if __name__ == "__main__" and "--stage4" in sys.argv:
    stage4()


def stage5():
    """檜原村のバス停の位置（OSM）。物件のおおよその位置を決めるため"""
    q = '[out:json][timeout:60];area["name"="檜原村"]->.a;(node["highway"="bus_stop"](area.a);node["public_transport"="platform"](area.a););out;'
    import urllib.request as ur
    body = urllib.parse.urlencode({"data": q}).encode()
    for ep in ["https://overpass-api.de/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter", "https://overpass.private.coffee/api/interpreter"] * 4:
        time.sleep(20)
        try:
            req = ur.Request(ep, data=body, headers={"User-Agent": "kominkacho-site-builder/1.0"})
            j = json.loads(ur.urlopen(req, timeout=120).read())
            stops = sorted({(e["tags"].get("name", ""), round(e["lat"], 5), round(e["lon"], 5)) for e in j["elements"]})
            (OUT / "hinohara_stops.json").write_text(json.dumps(stops, ensure_ascii=False, indent=0), encoding="utf-8")
            print("stops", len(stops))
            return
        except Exception as ex:
            print("fail", ep, ex)


if __name__ == "__main__" and "--stage5" in sys.argv:
    stage5()
