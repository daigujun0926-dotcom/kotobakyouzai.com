# ことばの教材えらび

発達支援教材の目的別ガイド。公開URL: https://kotobakyouzai.com/

## 現行トップページ（教材30点）の確認
```sh
python3 -m http.server 8000
python3 tests/test_catalog.py
node tests/test_catalog_logic.cjs
# 任意: Chromium + Python Playwright がインストールされている場合
python3 tests/catalog_browser_smoke.py
```

トップは30商品のカード・比較表がHTMLに含まれ、JavaScriptなしでも商品リンクを使用できます。JavaScript有効時は目的・使う人・キーワードで絞り込み、12件ずつ表示します。記事は `articles/` 配下の30本です。

旧 `tests/test_site.py`、`tests/test_logic.cjs`、`tests/browser_smoke.py` は旧構成（8商品・旧記事パス・共通JS）向けです。現行トップページのテストは上記の3ファイルを使用してください。

運営者向け手順・公開前チェック: [docs/operations.md](docs/operations.md) / [教材カタログ更新時の確認](docs/catalog-maintenance.md)。
