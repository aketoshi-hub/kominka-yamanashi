"""LIFULL HOME'S 空き家バンク（自治体が登録・管理する物件）から古い家を集める（Actions）。
引数: 府県slug（カンマ区切り）。data/raw/homes/{pref}.json に一覧と、築1955年以前・築年不明の詳細を保存。
--probe で一覧1ページ目のHTMLを data/raw/homes/{pref}_p1.html に保存するだけ。"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "homes"
BASE = "https://www.homes.co.jp/akiyabank/"
PREF = {"okayama": "chugoku/okayama", "hiroshima": "chugoku/hiroshima", "hokkaido": "hokkaido/hokkaido",
        "osaka": "kansai/osaka", "nara": "kansai/nara", "chiba": "kanto/chiba"}
FIELDS = ["所在地", "価格", "賃料", "建物構造", "築年月(築年数)", "建物面積(建物面積計測方式)", "地上階", "間取り",
          "土地面積(土地面積計測方式)", "交通", "地目", "現況", "引き渡し状況", "取引態様", "備考"]


WAIT = 7
STOP = {"n": 0}


def soup(url):
    """ゆっくり読む。中身が空なら60秒おいて1回だけ読み直し、続けて空なら打ち切る"""
    for i in range(2):
        time.sleep(WAIT)
        b, f, _ = get(url, 60)
        s = BeautifulSoup(b, "lxml")
        if len(s.get_text(strip=True)) > 500:
            STOP["n"] = 0
            return s, f
        time.sleep(60)
    STOP["n"] += 1
    if STOP["n"] >= 3:
        raise RuntimeError("STOP 空のページが続いたので打ち切り")
    return s, f


REGIONS = ["hokkaido", "tohoku", "hokkaido_tohoku", "kanto", "shutoken", "koshinetsu", "hokuriku", "tokai", "kansai", "kinki", "chugoku", "shikoku", "kyushu", "kyushu_okinawa"]


def find_path(pref):
    slug = PREF[pref].split("/")[1]
    for r in [PREF[pref].split("/")[0]] + REGIONS:
        try:
            get(BASE + f"{r}/{slug}/", 30)
            return f"{r}/{slug}"
        except Exception:
            time.sleep(0.3)
    return PREF[pref]


def list_all(pref):
    PREF[pref] = find_path(pref)
    print(pref, "path", PREF[pref], flush=True)
    seen, rows, page = set(), [], 1
    while page < 120:
        u = BASE + PREF[pref] + (f"?page={page}" if page > 1 else "/")
        try:
            s, f = soup(u)
        except Exception as ex:
            print("list fail", pref, page, ex)
            break
        new = 0
        for a in s.find_all("a", href=re.compile(r"/akiyabank/b-\d+")):
            h = urllib.parse.urljoin(f, a["href"]).split("?")[0].split("#")[0]
            if h in seen:
                continue
            seen.add(h)
            new += 1
            card = a
            for _ in range(6):
                if card.parent is None:
                    break
                card = card.parent
                if len(card.get_text(" ", strip=True)) > 80:
                    break
            rows.append({"url": h, "card": re.sub(r"\s+", " ", card.get_text(" ", strip=True))[:600]})
        print(pref, "page", page, new, flush=True)
        if not new:
            break
        page += 1
    return rows


def year_of(t):
    m = re.search(r"(1[89]\d\d|20\d\d)年", t or "")
    return int(m.group(1)) if m else None


def detail(url):
    s, f = soup(url)
    txt = re.sub(r"\s+", " ", s.get_text(" ", strip=True))
    rec = {"url": f, "title": (s.title.string or "").strip() if s.title else ""}
    for th in s.find_all(["th", "dt"]):
        k = th.get_text(" ", strip=True)
        if k in FIELDS:
            v = th.find_next_sibling(["td", "dd"])
            if v:
                rec[k] = re.sub(r"\s+", " ", v.get_text(" ", strip=True))[:1500]
    m = re.search(r"Point (.{0,400}?) お問合せ", txt)
    rec["point"] = m.group(1) if m else ""
    m = re.search(r"問合せ先情報 (.{0,300}?) 電話でお問合せ", txt)
    rec["contact"] = m.group(1) if m else ""
    imgs = []
    for im in s.find_all("img"):
        src = im.get("data-src") or im.get("src") or ""
        if "image" in src and src.startswith("http") and src not in [x[1] for x in imgs]:
            imgs.append([im.get("alt", ""), src])
    rec["images"] = imgs[:40]
    rec["text"] = txt[:6000]
    return rec


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    prefs = args[0].split(",") if args else list(PREF)
    if "--probe" in sys.argv:
        for p in prefs:
            for u in (BASE + PREF[p] + "/", BASE + PREF[p] + "/list/"):
                try:
                    b, f, _ = get(u, 60)
                    (OUT / f"{p}_{'list' if 'list' in u else 'top'}.html").write_bytes(b)
                    print(u, "ok", len(b))
                except Exception as ex:
                    print(u, ex)
        return
    for p in prefs:
        try:
            run(p)
        except RuntimeError as ex:
            print(p, ex)


def run(p):
    if True:
        rows = list_all(p)
        out = {"pref": p, "count": len(rows), "rows": rows, "details": []}
        for r in rows:
            if re.match(r"(売買|賃貸)土地", r["card"]) or re.search(r"^\S*\s*(売買|賃貸)土地", r["card"]):
                continue
            try:
                d = detail(r["url"])
            except RuntimeError:
                (OUT / f"{p}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
                raise
            except Exception as ex:
                print("detail fail", r["url"], ex)
                continue
            y2 = year_of(d.get("築年月(築年数)", ""))
            if y2 and y2 > 1955:
                continue
            if not d.get("建物構造") and "土地" in d.get("title", ""):
                continue
            out["details"].append(d)
            print(p, y2, d.get("title", "")[:40], flush=True)
            (OUT / f"{p}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        (OUT / f"{p}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
