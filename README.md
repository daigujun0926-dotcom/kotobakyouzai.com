# ことばの教材えらび

発達支援教材の目的別ガイド。公開URL: https://kotobakyouzai.com/

## ローカル確認
```sh
python3 -m http.server 8000
python3 -m unittest discover -s tests
node tests/test_logic.cjs
# 任意: Chromium + Python Playwright がインストールされている場合
python3 tests/browser_smoke.py
```

トップは商品カード・比較表がHTMLに含まれ、JavaScriptなしでもリンクが使用可能です。記事は `articles/toys/` と `articles/picture-books/`。共通CSS/JSは `assets/`。

運営者向け手順・公開前チェック: [docs/operations.md](docs/operations.md)。
