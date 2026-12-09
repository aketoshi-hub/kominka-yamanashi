"""空き家コンシェルジュ型の空き家バンク（美咲町・高梁市・奈良の各市町村など、/bank/{番号}/ のページ）の本文から項目を取り出す。
data/raw/banks/{名}.json（collect_banks.py）を読む add_*.py から使う。"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ["所在地", "物件の所在地", "賃貸", "売買", "売却", "価格", "用途", "種類", "構造", "建物構造", "間取り", "敷地面積", "建築面積", "延床面積", "延べ床面積",
       "建築時期", "築年数", "空き家になった時期", "空き家年数", "補修の要否", "修繕の要否", "修繕の負担", "設備等", "電気", "風呂", "ガス", "トイレ", "水道",
       "キッチン", "駐車スペース", "駐車場", "ペット", "付帯物件", "空き地等", "周辺状況", "周辺環境", "交通", "周辺施設", "特記事項", "マップ", "物件概要", "物件の概要", "エリア", "登録番号", "交渉状況"]
ERA = {"明治": 1867, "大正": 1911, "昭和": 1925}


def load(name):
    return {x["url"]: x for x in json.loads((ROOT / "data" / "raw" / "banks" / f"{name}.json").read_text(encoding="utf-8"))["details"] if x.get("body")}


def year_of(s):
    s = s.translate(str.maketrans("０１２３４５６７８９", "0123456789"))
    m = re.search(r"(明治|大正|昭和)\s*(元|\d{1,2})\s*年", s)
    if m:
        return ERA[m.group(1)] + (1 if m.group(2) == "元" else int(m.group(2)))
    m = re.search(r"(1[89]\d\d)\s*年", s)
    return int(m.group(1)) if m else None


def parse(body):
    b = re.sub(r"\s+", " ", body)
    for l in LAB:  # 「構 造」「敷 地面積」のように字の間に空白がある書き方をそろえる
        if len(l) > 1:
            b = re.sub(r"(?<!\S)" + r" ?".join(map(re.escape, l)) + r"(?=\s)", l, b)
    i = max(b.find("akiya information bank"), b.find("登録番号"), 0)
    core = b[i:]
    j = core.find("マップ")
    core = core[:j] if j > 0 else core[:3000]
    pos = sorted((m.start(), l, m.end()) for l in LAB for m in re.finditer(r"(?<!\S)" + l + r"(?=\s)", core))
    f = {}
    for k, (s, l, e) in enumerate(pos):
        v = core[e:pos[k + 1][0] if k + 1 < len(pos) else len(core)].strip()
        if l not in f and v:
            f[l] = v
    st = re.findall(r"(?:交渉状況|登録番号\s*\S+)\s*(受付中|契約交渉中|内覧中|契約済|受付停止中|交渉中|成約済|商談中)", b)
    f["_status"] = st[-1] if st else ""
    f["_core"] = core
    return f


def money(s):
    """'200万円 上水道…' → 200（万円）。'要相談' や '-' は None"""
    m = re.match(r"\s*([\d,]+(?:\.\d+)?)\s*万円", s or "")
    return float(m.group(1).replace(",", "")) if m else None


def sqm(s):
    m = re.search(r"([\d,]+(?:\.\d+)?)\s*(?:㎡|平方)", (s or "").replace(" ", ""))
    return float(m.group(1).replace(",", "")) if m else None


def photos(rec, limit=40):
    out = []
    for u in rec.get("imgs", []):
        if "/uploads/" not in u:
            continue
        u = re.sub(r"-\d+x\d+(\.\w+)$", r"\1", u)
        if u not in out:
            out.append(u)
    return out[:limit]
