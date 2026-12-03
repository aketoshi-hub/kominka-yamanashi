# 山梨古民家帖（非公式）

山梨県と市町村の空き家バンク等の公開情報から、古民家だけを選んで市町村別に整理する静的サイト。運営：未来エージェンシー株式会社。

- データ：data/properties.json（物件）、data/munis.json（市町村の窓口・出典）
- ビルド：`python3 scripts/build.py` → public/（`--private` で noindex）
- 公開：Cloudflare Pages（ビルドコマンド `python3 scripts/build.py`、出力 `public`）
- 写真は元資料の著作権があるため転載しない。文章は事実をもとに書き起こす。
