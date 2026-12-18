# 運営・公開前チェック

## 検証済み変更
- 全商品リンクをAmazon.co.jpの直接商品URLに統一（ISBN/ASIN、kotobakyouzai-22）。タグが付いているだけでは成果計上を保証できない。
- 価格を表示する場合はAmazon販売価格ではないこと、参照先と確認日を明記。
- 記事2本を個別URL化、タイトル・description・canonical・OG・構造化データ・サイトマップを追加。
- 記事の発達情報の参考資料、AI作成補助・監修完了未確認を明記。運営者が内容と商品仕様を確認してから監修状況を更新。
- 比較表から個別カード・Amazonへ直接移動可能。JS無効でも商品カードと比較表は表示。
- 既存の画像・デザインは維持。ヒーロー画像は外部ファイル化。Amazon商品画像は外部URLを参照し、画像失敗時にリンクは維持。
- 収益シミュレーター: /tools/revenue/（noindex、メニュー非掲載。認証保護ではない）。

## 公開前に運営者が確認すること
1. Amazonアソシエイト・セントラルでこのドメインを登録済みか、IDが有効か、リンク作成ツールで全ASIN・商品名が一致するか確認。商品画像URLが正規に利用可能か確認。不明なら画像を削除するか使用許可を取得。購入による計上はこのPRでは確認できない。
2. 公開用メールまたはフォームURLを contact/index.html に設定。子どもの個人情報を公開で投稿しない案内を維持。
3. GA4はこのサイト専用の G-... を assets/config.js に設定。設定されるまで外部解析通信は発生しない。設定後、同意前はタグがロードされないこと、同意後に page_view・affiliate_click（asin/placement/page_path）が DebugView で受信することを確認。Google Analytics管理画面でも広告パーソナライズや拡張計測等の設定を点検すること。
4. Search Consoleでドメインの所有権を確認して sitemap.xml を送信。URL検査で個別記事を確認する。
5. GitHub Pages利用時は商用サイトの制限（https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits）を確認。商用利用可能なホスティングに移行する場合は別途選定、DNS変更・本番検証を行う。本PRではDNS・ホスティング・CNAMEを変更しない。
6. Chromiumの実機ブラウザー確認用 tests/browser_smoke.py、iPhone/Safariで確認。開発環境にChromiumバイナリがなく、このPRではブラウザーテストは未実行。記事の監修、画像使用許諾、Amazonリンクの成果計上は最終確認が必要。

参考：Amazon商品紹介の注意事項 https://affiliate.amazon.co.jp/help/node/topic/GKT6X2R3NGW5V23K 、紹介料率 https://affiliate.amazon.co.jp/help/node/topic/GRXPHT8U84RAYDXZ 。
