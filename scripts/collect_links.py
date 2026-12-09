"""指定ページのリンク一覧を保存する（Actions）。python scripts/collect_links.py <name> <url> [<url> ...] → data/raw/links/<name>.json"""
from __future__ import annotations
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_kyoto import page_rec  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "links"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    name, urls = sys.argv[1], sys.argv[2:]
    res = []
    for u in urls:
        try:
            r = page_rec(u)
            r["body"] = r.get("body", "")[:5000]
        except Exception as ex:
            r = {"url": u, "error": str(ex)}
        res.append(r)
        print(u, r.get("title", r.get("error")))
        time.sleep(0.5)
    (OUT / f"{name}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
