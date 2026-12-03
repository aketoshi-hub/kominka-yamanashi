"""楽園信州空き家バンク（長野県・県宅建協会）の「古民家風」から、古民家（1950年以前・築年不詳で古民家とある物件）を集める。
GitHub Actions で実行。出力 data/raw/nagano.json
"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://rakuen-akiya.jp"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"}
KW = urllib.parse.quote("古民家風")


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def list_ids():
    ids = []
    for pg in range(1, 10):
        url = f"{BASE}/housesearch/feature/?{'pg=%d&' % pg if pg > 1 else ''}k[]={KW}"
        soup = BeautifulSoup(get(url), "html.parser")
        n = 0
        for a in soup.select('a[href*="/bukken/"]'):
            m = re.search(r"/bukken/(\d+)/", a["href"])
            if m and m.group(1) not in ids:
                ids.append(m.group(1)); n += 1
        if not n:
            break
        time.sleep(2)
    return ids


def detail(bid):
    url = f"{BASE}/bukken/{bid}/"
    soup = BeautifulSoup(get(url), "html.parser")
    kv = {}
    for tr in soup.select("tr"):
        cells = tr.find_all(["th", "td"])
        for i in range(0, len(cells) - 1, 2):
            k = cells[i].get_text(" ", strip=True)
            v = cells[i + 1].get_text(" ", strip=True)
            if k and k not in kv and len(k) < 20:
                kv[k] = v
    text = soup.get_text("\n", strip=True)
    kind = "中古住宅" if "中古住宅" in (soup.title.string or "") or kv.get("価格") else ""
    title = ""
    for sel in ["h1", "h2", ".bukken_title", ".catch"]:
        el = soup.select_one(sel)
        if el and len(el.get_text(strip=True)) > 4:
            title = el.get_text(" ", strip=True); break
    # 窓口
    office = {}
    m = re.search(r"相談窓口\s*\n(.+?)\n所在地\s*\n(.+?)\n.*?電話\s*\n?([\d\-（）\(\)内線 ]+)", text, re.S)
    if m:
        office = {"name": m.group(1).strip(), "addr": m.group(2).strip(), "tel": m.group(3).strip()}
    imgs = []
    for im in soup.select('img[src*="/img/bukken/"]'):
        s = urllib.parse.urljoin(url, im["src"])
        if s not in imgs:
            imgs.append(s)
    pr = ""
    m = re.search(r"(?:PR|おすすめ|コメント)[^\n]*\n(.{10,400}?)\n", text)
    if m:
        pr = m.group(1)
    return {"id": bid, "url": url, "kv": kv, "title": title, "office": office, "images": imgs[:12], "text": text[:6000]}


def main():
    ids = list_ids()
    print("ids", len(ids))
    out = []
    for bid in ids:
        try:
            d = detail(bid)
            out.append(d)
            print(bid, d["kv"].get("所在地"), d["kv"].get("完成年月"), d["kv"].get("価格"))
        except Exception as ex:
            print("fail", bid, ex)
        time.sleep(2)
    (ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(ROOT / "data" / "raw" / "nagano.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
