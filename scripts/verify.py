"""掲載内容の確認（Actions で実行）。物件ごとに元の掲載（ページかPDF）を読み直し、
値段・延床・土地面積・築年・物件番号・所在地が元の文にあるかを照らす。成約・掲載終了の言葉や、ページが消えたかも見る。
結果は data/verify.json。build.py は「消えた」「数字が合わない」物件を公開しない（data/verify_ok.json で人が確かめた項目は通す）。
  python scripts/verify.py            全件
  python scripts/verify.py ID ID ...  指定の物件だけ
"""
from __future__ import annotations
import json, re, sys, time, unicodedata, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import get  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PROPS = ROOT / "data" / "properties.json"
OUT = ROOT / "data" / "verify.json"
JST = timezone(timedelta(hours=9))
GONE = re.compile(r"成約済|成約しました|契約済|売約済|商談中|掲載(は)?終了|募集(は)?終了|この物件は(現在)?(公開|掲載)されていません|お探しのページ(は|が)見つかりません|存在しないか、?現在公開されていません")


def norm(t):
    t = unicodedata.normalize("NFKC", t or "")
    t = t.translate(str.maketrans("櫻澤濱嶋邊邉髙﨑", "桜沢浜島辺辺高崎"))
    return re.sub(r"\s+", "", t).replace(",", "").replace("，", "")


def source_text(p):
    u = p.get("pdf") or p.get("url")
    if not u:
        return None, None, "元の掲載のアドレスがない"
    try:
        b, final, ct = get(u, 90)
    except urllib.error.HTTPError as ex:
        return u, None, f"HTTP {ex.code}"
    except Exception as ex:
        return u, None, str(ex)[:120]
    if u.lower().endswith(".pdf") or "pdf" in (ct or ""):
        import fitz
        doc = fitz.open(stream=b, filetype="pdf")
        return u, " ".join(pg.get_text("text") for pg in doc), None
    from bs4 import BeautifulSoup
    s = BeautifulSoup(b, "html.parser")
    for t in s(["script", "style"]):
        t.decompose()
    text = s.get_text(" ", strip=True)
    if "city.hokuto.yamanashi.jp" in u:
        # 北杜市の物件ページには大字がなく、一覧ページの行にだけ所在地がある
        try:
            lb, _, _ = get(u.rsplit("/", 1)[0] + "/", 60)
            ls = BeautifulSoup(lb, "html.parser")
            num = u.rsplit("/", 1)[-1]
            for a in ls.find_all("a", href=re.compile(re.escape(num))):
                row = a.find_parent(["li", "tr", "div"]) or a
                text += " 一覧: " + row.get_text(" ", strip=True)
        except Exception:
            pass
    return u, text, None


def with_list(p, t):
    """番号が一覧表にしか出ない掲載（長南町のPDFなど）は、一覧ページの文字も足して照らす"""
    if not p.get("list_url") or t is None:
        return t
    try:
        from bs4 import BeautifulSoup
        lb, _, _ = get(p["list_url"], 60)
        return t + " 一覧: " + BeautifulSoup(lb, "html.parser").get_text(" ", strip=True)
    except Exception:
        return t


def num_forms(x):
    x = float(x)
    out = {f"{x:g}", f"{x:.2f}", f"{x:.1f}"}
    if x == int(x):
        out.add(str(int(x)))
    return out


def era_forms(y):
    out = {str(y)}
    for name, short, start in (("明治", "M", 1868), ("大正", "T", 1912), ("昭和", "S", 1926)):
        n = y - start + 1
        if 1 <= n <= 64:
            out |= {f"{name}{n}", f"{short}{n}"}
            if n == 1:
                out.add(f"{name}元")
    return out


def check(p, t):
    nt = norm(t)
    c = {}
    if p.get("price"):
        pr = int(p["price"]) if float(p["price"]) == int(p["price"]) else p["price"]
        c["price"] = any(f in nt for f in (f"{pr}万", f"{int(float(pr) * 10000)}円", f"{int(float(pr) * 10000)}"))
    else:
        nums = re.findall(r"\d+(?:\.\d+)?", norm(p.get("price_text", "")).replace("千", "000"))
        if "万" in p.get("price_text", "") and "月" in p.get("price_text", ""):
            m = re.search(r"月(\d+)万(\d)千", norm(p["price_text"]))
            yen = int(m.group(1)) * 10000 + int(m.group(2)) * 1000 if m else None
            m2 = re.search(r"月(\d+(?:\.\d+)?)万円", norm(p["price_text"]))
            yen = yen or (int(float(m2.group(1)) * 10000) if m2 else None)
            if yen:
                c["price"] = str(yen) in nt or f"{yen / 10000:g}万" in nt
        elif re.search(r"月(\d+)円", norm(p.get("price_text", ""))):
            yen = int(re.search(r"月(\d+)円", norm(p["price_text"])).group(1))
            c["price"] = str(yen) in nt or f"{yen / 10000:g}万" in nt
    for k in ("floor_area", "land_area"):
        if p.get(k):
            c[k] = any(f in nt for f in num_forms(p[k]))
    if p.get("floor_area") and not c["floor_area"]:
        # 階ごとに書かれた面積（1F:56.7m2、2F:38.88m2 など）の合計で照らす
        a = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)(?:m2|㎡|平方メートル)", nt)]
        c["floor_area"] = any(abs(a[i] + a[j] - p["floor_area"]) < 0.015 for i in range(len(a)) for j in range(i + 1, len(a)))
    if p.get("year"):
        c["year"] = any(f in nt for f in era_forms(p["year"]))
        if not c["year"]:
            # 推定・伝聞の築年は掲載の言い方（築約130年、1820〜1830、明治初〜中期など）で照らす
            b = norm(re.sub(r"（.*?）|\(.*?\)", "", p.get("built", "")))
            nums = [n for n in re.findall(r"\d{2,4}", b)]
            eras = re.findall(r"江戸|明治|大正|昭和|戦前", b)
            if nums:
                c["year"] = all(n in nt for n in nums)
            elif eras:
                c["year"] = any(e in nt for e in eras)
    no = re.sub(r"^(物件番号|登録番号|物件登録番号|ページID)\s*", "", p.get("src_no", ""))
    if no and not no.startswith("ページ"):
        nn = norm(no)
        digits = re.findall(r"\d+", nn)
        c["src_no"] = nn in nt or (bool(digits) and all(d in nt for d in digits))
    pl = norm(re.sub(r"（.*?）|\(.*?\)", "", p.get("place", "")).split(" ")[-1])
    pl = re.sub(r"^(葵区|清水区)", "", pl)
    if pl and pl != "市内":
        c["place"] = pl in nt or pl.replace("大字", "") in nt
    return c


def main():
    props = json.loads(PROPS.read_text(encoding="utf-8"))
    ids = {x for a in sys.argv[1:] for x in a.split(",") if x}
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res = dict(old) if ids else {}
    cache = {}
    for p in props:
        if ids and p["id"] not in ids:
            continue
        u = p.get("pdf") or p.get("url")
        if u not in cache:
            cache[u] = source_text(p)
            time.sleep(0.8)
        u, t, err = cache[u]
        r = {"url": u, "checked": datetime.now(JST).strftime("%Y-%m-%d %H:%M")}
        if err:
            r["status"] = "gone" if re.match(r"HTTP (404|410)", err) else "error"
            r["error"] = err
        else:
            r["checks"] = check(p, with_list(p, t))
            nt0 = unicodedata.normalize("NFKC", t)
            # 検索の絞り込み欄（交渉状況 指定なし 受付中 契約交渉中 … 契約済）の言葉は数えない
            g = next((m for m in GONE.finditer(nt0) if not re.search(r"指定なし|受付停止中|絞り込|検索", nt0[max(0, m.start() - 60): m.end() + 40])), None)
            r["status"] = "ok" if all(v for v in r["checks"].values()) else "mismatch"
            if r["status"] == "mismatch":
                d = ROOT / "data" / "verify_src"
                d.mkdir(exist_ok=True)
                (d / f'{p["id"]}.txt').write_text(unicodedata.normalize("NFKC", t)[:20000], encoding="utf-8")
            if g:
                r["gone_word"] = g.group(0)
                i = g.start()
                r["gone_ctx"] = unicodedata.normalize("NFKC", t)[max(0, i - 60): i + 40]
                if r["status"] == "mismatch":
                    r["status"] = "gone"
        res[p["id"]] = r
        print(p["id"], r["status"], {k: v for k, v in r.get("checks", {}).items() if not v}, r.get("gone_word", ""), r.get("error", ""))
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    st = {}
    for r in res.values():
        st[r["status"]] = st.get(r["status"], 0) + 1
    print("summary", st)


if __name__ == "__main__":
    main()
