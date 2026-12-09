"""静岡・埼玉の山あいの市町の空き家バンク物件ページを集める（Actions）。data/raw/ss/items_<pref>.json"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "ss"
LISTS = {
 "shizuoka": {
  "静岡市": "https://www.city.shizuoka.lg.jp/okushizuoka/s013262.html",
  "浜松市": "https://www.city.hamamatsu.shizuoka.jp/hamalife/eriasumai/akiyabanku2.html",
  "藤枝市": "https://www.city.fujieda.shizuoka.jp/soshiki/sports_bunka/chusankan/gyomu/1/index.html",
  "掛川市": "https://kakegawa-lb.jp/estate_information/",
  "森町": "https://www.town.morimachi.shizuoka.jp/gyosei/machinososhiki/teijusuishinka/ijukoryugakari/2/2/380.html",
  "松崎町": "https://izu-iju.jp/real-estate/",
  "西伊豆町": "https://www.town.nishiizu.shizuoka.jp/kakuka/machizukuri/kikaku/akiyabank_bukken.html",
  "河津町": "https://www.town.kawazu.shizuoka.jp/ijuu/akiyainfo/",
  "南伊豆町": "https://www.town.minamiizu.shizuoka.jp/docs/2013030500011/",
  "富士宮市": "https://www.fujinomiya-life.com/estate/",
  "伊豆市": "https://iju.city.izu.shizuoka.jp/akiya.html",
 },
 "saitama": {
  "越生町": "https://www.town.ogose.saitama.jp/ogoseikatsu/kurasu/akiyabanku/1450770585203.html",
  "小川町": "https://www.town.ogawa.saitama.jp/gyosei/sosiki/13/4/5191.html",
  "ときがわ町": "https://www.town.tokigawa.lg.jp/info/1012",
  "東秩父村": "http://www.higashichichibu-akiya.jp/riyou/r-list.php",
  "飯能市": "https://www.city.hanno.lg.jp/kurashi_seikatsukankyo/akiya_reform/akiyabank/index.html",
  "秩父地域": "https://chichibuakiyabank.com/",
  "嵐山町": "https://www.town.ranzan.saitama.jp/0000003403.html",
  "北部地域": "https://www.city.kumagaya.lg.jp/kurashi/seikatsu/1002295/1002298.html",
 },
}
PAT = re.compile(r"登録番号|/property/\d|/info/\d|No\.?\s*\d|番号|売買|賃貸|売却|万円|estate|property|bukken|rent/|sale/|\.pdf$|akiya.*\d", re.I)
NAV = re.compile(r"要綱|申込|申請|様式|登録したい|所有者|チラシ|補助|制度|流れ|よくある|お問い合わせ|プライバシー|サイトマップ|ログイン|faq|contact|seller|news", re.I)


def soup(url):
    b, f, ct = get(url)
    return BeautifulSoup(b, "html.parser"), f, ct


def text_of(s):
    m = s.find("main") or s.find("article") or s.find(id=re.compile("content|main|honbun", re.I)) or s.body or s
    for t in m.find_all(["script", "style", "nav", "header", "footer"]):
        t.decompose()
    return m, re.sub(r"\s+", " ", m.get_text(" ", strip=True))


def pdf_txt(url):
    import fitz
    b, _, _ = get(url, 90)
    doc = fitz.open(stream=b, filetype="pdf")
    return re.sub(r"\s+", " ", " ".join(p.get_text("text") for p in doc))[:6000], doc.page_count


def crawl(name, url):
    out = []
    try:
        s, f, _ = soup(url)
    except Exception as ex:
        return [{"list": url, "error": str(ex)}]
    host = urllib.parse.urlparse(f).netloc
    pages = [(s, f)]
    # ページ送り
    for a in s.find_all("a", href=True):
        h = urllib.parse.urljoin(f, a["href"])
        if re.search(r"/page/\d+/?$|[?&]page=\d+|pageID=\d+|[?&]paged=\d+", h) and urllib.parse.urlparse(h).netloc == host and len(pages) < 12 and h not in [x[1] for x in pages]:
            try:
                s2, f2, _ = soup(h)
                pages.append((s2, f2))
            except Exception:
                pass
    m0, t0 = text_of(BeautifulSoup(str(s), "html.parser"))
    out.append({"list": f, "text": t0[:6000]})
    seen = {f}
    for sp, fu in pages:
        for a in sp.find_all("a", href=True):
            t = a.get_text(" ", strip=True)
            h = urllib.parse.urljoin(fu, a["href"]).split("#")[0]
            if h in seen or not h.startswith("http"):
                continue
            nh = urllib.parse.urlparse(h).netloc
            if nh != host and not h.lower().endswith(".pdf"):
                continue
            if not PAT.search(t + " " + h) or NAV.search(t):
                continue
            seen.add(h)
            if len(out) > 120:
                break
            try:
                if h.lower().endswith(".pdf"):
                    tx, n = pdf_txt(h)
                    out.append({"muni": name, "link": t[:80], "url": h, "pdf": True, "pages": n, "text": tx})
                else:
                    s3, f3, ct = soup(h)
                    if ct != "text/html":
                        continue
                    m, tx = text_of(s3)
                    imgs = [urllib.parse.urljoin(f3, i.get("data-src") or i.get("src") or "") for i in m.find_all("img")]
                    pdfs = [(x.get_text(" ", strip=True)[:60], urllib.parse.urljoin(f3, x["href"])) for x in m.find_all("a", href=True) if x["href"].lower().endswith(".pdf")]
                    out.append({"muni": name, "link": t[:80], "url": f3, "title": (s3.title.string or "").strip() if s3.title else "",
                                "text": tx[:6000], "imgs": [i for i in imgs if re.search(r"\.(jpe?g|png|webp)", i, re.I)][:20], "pdfs": pdfs[:10]})
            except Exception as ex:
                out.append({"muni": name, "link": t[:80], "url": h, "error": str(ex)})
            time.sleep(0.6)
    return out


LISTS2 = {"saitama2": {
  "秩父地域": "https://chichibuakiyabank.com/property",
  "ときがわ町": "https://www.town.tokigawa.lg.jp/info/1012",
  "飯能市": "https://www.city.hanno.lg.jp/kurashi_seikatsukankyo/akiya_reform/akiyabank/3962.html",
}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lists = LISTS2 if "--two" in sys.argv else LISTS
    for pref, d in lists.items():
        res = {}
        for name, url in d.items():
            res[name] = crawl(name, url)
            print(pref, name, len(res[name]))
        (OUT / f"items_{pref}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
