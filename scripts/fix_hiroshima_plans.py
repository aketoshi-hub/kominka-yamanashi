"""広島の間取図の手当て（目で確かめた結果）。photos.json の該当画像に plan を立て、物件資料PDFの間取りページを足す。
  python3 scripts/fix_hiroshima_plans.py   （data/raw/plans/review が残っている間に実行）"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / "data" / "photos.json"
FLAG = {"miyoshi-284": [10], "akitakata-686": [10], "miyoshi-286": [13], "miyoshi-233": [14], "mihara-325": [2], "miyoshi-168": [15],
        "miyoshi-240": [16], "miyoshi-190": [12], "miyoshi-276": [11, 18], "takehara-131": [11], "mihara-335": [2], "mihara-315": [3],
        "akitakata-666": [10], "takehara-219": [3], "miyoshi-261": [16], "sera-6-12": [6]}
# 北広島町の物件資料は1枚に写真・間取り・地図が並ぶので、右上の間取りの枠だけ切り出す
SHEET = ["kitahiroshima-369", "kitahiroshima-496", "kitahiroshima-527", "kitahiroshima-541", "kitahiroshima-558"]
WHOLE = ["akiota-334", "akitakata-116", "hatsukaichi-r4b-15", "higashihiroshima-b26-017", "miyoshi-215", "takehara-169"]
COVER = {"takehara-225": 4}


def main():
    d = json.loads(P.read_text(encoding="utf-8"))
    for k, idx in FLAG.items():
        ims = d["props"]["hiroshima-" + k]["images"]
        for i in idx:
            ims[i - 1]["plan"] = True
            ims[i - 1]["caption"] = ims[i - 1].get("caption") or "間取り図"
    for k in SHEET + WHOLE:
        key = "hiroshima-" + k
        src = ROOT / "data" / "raw" / "plans" / "review" / key / "pdf1-p1.jpg"
        dst = ROOT / "site" / "static" / "photos" / key / "plan-p1.jpg"
        if src.exists():
            im = Image.open(src).convert("RGB")
            if k in SHEET:
                w, h = im.size
                im = im.crop((int(w * 0.505), int(h * 0.04), int(w * 0.975), int(h * 0.5)))
            im.save(dst, quality=88)
        if not dst.exists():
            continue
        w, h = Image.open(dst).size
        ims = [x for x in d["props"][key]["images"] if not x["file"].endswith("plan-p1.jpg")]
        ims.append({"file": f"photos/{key}/plan-p1.jpg", "caption": "間取り図（物件資料）", "plan": True, "w": w, "h": h})
        d["props"][key]["images"] = ims
    for k, n in COVER.items():
        ims = d["props"]["hiroshima-" + k]["images"]
        ims.insert(0, ims.pop(n - 1))
    P.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
