"""番号を順にたどって物件ページを集める（Actions）。python scripts/collect_ids.py <名> <URLの型 {}が番号> <開始> <終了>
出力 data/raw/banks/<名>.json {"list": [], "details": [...]}（collect_banks と同じ形）"""
import json, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_seeds import page  # noqa: E402

name, tpl = sys.argv[1], sys.argv[2]
# 開始にカンマ区切りの番号を渡すと、その番号だけたどる（終了は無視）
IDS = sys.argv[3].split(",") if "," in sys.argv[3] else range(int(sys.argv[3]), int(sys.argv[4]) + 1)
dets = []
for i in IDS:
    u = i if tpl == "-" else tpl.replace("{}", str(i))  # 型に - を渡すと、番号の代わりにURLの並び
    try:
        rec, links = page(u)
        if rec.get("ct") == "html":
            rec["links"] = [[x, y] for x, y in links if re.search(r"\.pdf$|\.jpe?g$|\.png$|間取|図面", x + y, re.I)][:60]
        if len(rec.get("body", "")) > 200:
            dets.append(rec)
    except Exception as ex:
        pass
    time.sleep(0.4)
out = Path(__file__).resolve().parent.parent / "data" / "raw" / "banks" / f"{name}.json"
out.write_text(json.dumps({"list": [], "details": dets}, ensure_ascii=False, indent=0), encoding="utf-8")
print(name, len(dets))
