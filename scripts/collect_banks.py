"""空き家バンクの一覧から物件の詳細ページを全部たどって集める（Actions）。
引数: 下の SITES の名（カンマ区切り）。出力 data/raw/banks/{名}.json  {"list": [...], "details": [...]}"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_seeds import page  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "banks"
V = lambda host: ([f"https://{host}/bank/"], r"/bank/page/\d+/?$", r"/bank/(?!page/)[^/?#]+/?$")
SITES = {
    # 岡山
    "misaki": V("misaki-akiyabank.com"), "takahashi": V("takahashi-akiyabank.com"),
    "yakage": (["https://www.town.yakage.okayama.jp/ijyu/vacant-house/house.html"], r"house\d*\.html$|page=\d+", r"/vacant-house/\d+\.html$"),
    "kumenan": (["https://www.town.kumenan.lg.jp/iju/property/property_list.html"], r"property_list.*\.html$", r"/iju/property/\d+\.html$"),
    "ibara": (["https://ibaragurashi.jp/cgi-bin/mt/mt-cdsearch.cgi?search=%25&IncludeBlogs=12&blog_id=12"], r"mt-cdsearch\.cgi.*(page|offset|limit)", r"/house-detail/akiya/[^/]+\.html$"),
    "akaiwa": (["https://www.city.akaiwa.lg.jp/iju/sumu/akiya/bukken.html"], r"bukken\d*\.html$", r"sumai-okayama|/bukken/|detail"),
    # 奈良
    "naracity": V("naracity-akiyabank.com"), "uda": V("udacity-akiyabank.com"), "sakurai": V("sakuraicity-akiyabank.com"),
    "gojo": V("gojocity-akiyabank.com"), "gose": V("gosecity-akiyabank.com"), "shimoichi": V("shimoichi-akiyabank.com"),
    "tenkawa": V("tenkawa-akiyabank.com"), "yamazoe": V("yamazoe-akiyabank.com"), "katsuragi": V("katsuragi-akiyabank.com"),
    "yamatokoriyama": V("yamatokoriyama-akiyabank.com"),
    # 大阪（大阪版・空家バンクの市町村ページ → 空家詳細情報）
    "osaka": ([f"http://bank.osaka-sumai-refo.com/akiya/{m}/" for m in "chihayaakasaka fujiidera habikino hannan ibaraki ikeda izumi izumiotsu izumisano kaizuka kanan kashiwara kawachinagano kumatori misaki moriguchi neyagawa nose osakasayama sennan suita taishi takaishi takatsuki tondabayashi toyonaka toyono yao".split()],
              r"/akiya/[a-z]+/?(\?|page|$)", r"\.pdf$|/akiya/[a-z]+/\d+|detail"),
    # 千葉
    "kamogawa": (["https://www.city.kamogawa.lg.jp/site/iju/list34.html"], r"/site/iju/list34(-\d+)?\.html$", r"/site/iju/\d+\.html$"),
    "otaki": (["https://www.town.otaki.chiba.jp/kanko_iju_bunka/kanko_iju/ijyu/2/1146.html", "https://www.town.otaki.chiba.jp/kanko_iju_bunka/kanko_iju/ijyu/2/index.html"], r"/ijyu/2/(index|\d+)\.html$", r"\.pdf$|/ijyu/2/\d+\.html$"),
    "chonan": (["https://www.town.chonan.chiba.jp/kurashi/jutaku/akiya/"], r"/akiya/(page/\d+/)?$|/akiya/[^/]+/$", r"wp-content/uploads/.*\.pdf$"),
    "mutsuzawa": (["https://www.town.mutsuzawa.chiba.jp/akiya"], r"/akiya/?(page/\d+/?)?$", r"/akiya/no-[^/]+/?$"),
    "minamiboso": (["https://www.minamibosocity-iju.jp/guide/house/vacant/"], r"/vacant/(page/\d+/)?(\?.*)?$", r"/vacant/[^/]+/?$|/house/[^/]+/\d+"),
    "isumi": (["https://uji-isumi.com/project"], r"/project(/page/\d+)?/?$|project-cat/(?!contracted)", r"/project/[^/]+/?$"),
    # 群馬（県の空き家関連情報ページ https://www.pref.gunma.jp/page/5689.html から）
    "nanmoku": (["https://nanmoku.org/blog/category/house-bank/release/"], r"/house-bank/release/page/\d+/?$", r"/blog/\d{4}/\d\d/\d\d/(housebank[^/]*|%e3%80%90no-\d+[^/]*|\d+)/?$"),
    "katashina": (["https://katashina-iju.jp/akiya-bank/"], r"/akiya-bank/(page/\d+/)?$", r"katashina-iju\.jp/akiya/[^/]+/?$"),
    "g_takayama": (["https://www.vill.takayama.gunma.jp/02chiiki/iju-teiju/akiya-bank/bukken.html"], r"/akiya-bank/bukken[^/]*\.html$", r"\.pdf$|/akiya-bank/bukken/.+\.html$"),
    "kanna": (["https://www.town.kanna.gunma.jp/soshiki/somuka_gikaijimukyoku/4/49.html"], r"^$", r"/somuka_gikaijimukyoku/4/\d+\.html$"),
    "kanra": (["https://www.town.kanra.lg.jp/kikaku/chousei/akiya/20200331163723.html"], r"^$", r"\.pdf$|/chousei/akiya/\d+\.html$"),
    "g_midori": (["https://www.city.midori.gunma.jp/kankyo/1001623/1001722/1005000/index.html"], r"/1005000/index\.html$", r"/1005000/\d+\.html$|\.pdf$"),
    "maebashi": (["https://www.city.maebashi.gunma.jp/soshiki/toshikeikakubu/kenchikujutaku/gyomu/2/1/31159.html"], r"^$", r"/material/files/group/63/R\d.*\.pdf$"),
    "shibukawa": (["https://www.city.shibukawa.lg.jp/kurashi/000048/000052/p005590.html"], r"^$", r"/manage/contents/upload/.*\.pdf$"),
    "g_ota": (["https://www.city.ota.gunma.jp/page/1150.html"], r"^$", r"/uploaded/attachment/\d+\.pdf$"),
    "nakanojo": (["https://www.town.nakanojo.gunma.jp/site/ijyu/1382.html"], r"^$", r"/uploaded/attachment/\d+\.pdf$"),
    "tatebayashi": (["https://www.city.tatebayashi.gunma.jp/sp008/060/050/20201120175324.html"], r"^$", r"\.pdf$"),
}


def run(name, cap_list=60, cap_detail=260):
    starts, lpat, dpat = SITES[name]
    hosts = {urllib.parse.urlparse(s).netloc for s in starts}
    q, seen, lists, dets = list(starts), set(starts), [], []
    dq = []
    while q and len(lists) < cap_list:
        u = q.pop(0)
        try:
            rec, links = page(u)
        except Exception as ex:
            lists.append({"url": u, "error": str(ex)[:200]}); continue
        finally:
            time.sleep(0.6)
        lists.append({"url": rec["url"], "body": rec.get("body", "")[:4000]})
        print("list", len(lists), u[:100], flush=True)
        for t, h in links:
            if h in seen or not h.startswith("http"):
                continue
            host = urllib.parse.urlparse(h).netloc
            if re.search(dpat, h) and (host in hosts or h.lower().endswith(".pdf") or name in ("akaiwa",)):
                seen.add(h); dq.append((h, t))
            elif host in hosts and re.search(lpat, h):
                seen.add(h); q.append(h)
    for h, t in dq[:cap_detail]:
        try:
            rec, links = page(h)
            rec["text"] = t
            if rec.get("ct") == "html":
                rec["links"] = [[a, b] for a, b in links if re.search(r"\.pdf$|\.jpe?g$|\.png$|間取|図面", a + b, re.I)][:60]
            dets.append(rec)
        except Exception as ex:
            dets.append({"url": h, "text": t, "error": str(ex)[:200]})
        print("detail", len(dets), h[:100], flush=True)
        time.sleep(0.6)
    return {"list": lists, "details": dets}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1].split(","):
        try:
            res = run(n)
        except Exception as ex:
            res = {"error": str(ex)}
        (OUT / f"{n}.json").write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
