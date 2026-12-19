# 商用ホスティング移行手順（Netlify）

## 設定
- 既存リポジトリを GitHub からインポートし、production branch を main にする。
- Free プラン（商用利用可、月間クレジット上限あり）。自動課金は有効にしない。
- ビルドコマンド: `bash scripts/build-netlify.sh`
- 公開ディレクトリ: `dist`
- `netlify.toml` で指定済み。既存の HTML、/articles/、/assets/、/privacy/、/contact/、/tools/revenue/、sitemap.xml、robots.txt を維持し、ソースの運営用ドキュメントとテストは配信対象外とする。
- 収益試算ページは従来どおり noindex / メニュー非掲載。認証保護はされていない。

## 切替チェックリスト
1. GitHub Pages は現状のまま保持しておく。
2. Netlify の仮ドメインで全ページ、商品リンク、画像、絞り込み、比較表を確認。公開版 canonical は https://kotobakyouzai.com/ を保持する。
3. Netlify Domain management で既存の kotobakyouzai.com を追加。新規ドメイン購入・移管は不要。画面で指定された DNS レコードを確認する。
4. ムームードメインの既存 DNS レコード（特に A / AAAA / CNAME、MX / TXT / CAA）を記録し、サイト配信に必要なレコードだけを変更する。メールや所有権確認のレコードには触れない。DNS の変更前に変更内容を提示し、承認を待つ。
5. DNS 反映後、独自ドメインの HTTPS 証明書が有効で、旧 URL と新 URL が一致して表示されることを確認。必要に応じて www のリダイレクトも検証する。
6. 独自ドメイン切替の確認が完了してから、旧 GitHub Pages の公開停止を行う（GitHub のリポジトリと履歴は残す）。問題時は記録した DNS レコードへ戻す。
7. Amazon アソシエイト ID、Search Console、GA4 の設定は既存値を維持し、後から実績確認する。
8. Free の利用量・デプロイ回数を監視。上限の到達でサイトが一時停止する可能性があるため、利用量に応じてプランを検討する。

## 公式資料
- 商用利用: https://www.netlify.com/solutions/web-applications/
- 料金: https://www.netlify.com/pricing/
- Git デプロイ: https://docs.netlify.com/start/quickstarts/deploy-from-repository/
- 外部 DNS: https://docs.netlify.com/manage/domains/configure-domains/configure-external-dns/
