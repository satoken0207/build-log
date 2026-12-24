# MTKSTUDIO

MTKSTUDIO（Windowsアプリの開発・提供を行う日本の個人事業）の公式サイト（静的HTML/CSS/JS、ビルド不要）。
トップは製品（Ninja Camera、見張り番）と事業者情報・サポート窓口を中心にし、試作ツールと開発ノートは「Labs」に置いています。
自宅住所・電話番号は掲載しません。問い合わせ先は info@mtkstudio.net（#contact）です。

現在の公開URL: https://mtkstudio.net/ （Worker mtkstudio。旧 workers.dev のURLでも同じ内容）
問い合わせ先: info@mtkstudio.net

NinjaCameraの既存URL `/project-pccamera` と操作ガイドのアンカーは維持します。
販売開始日・価格・試用期間・販売地域・Store掲載URLは未確定です。

## ローカルで見る

リポジトリのルートで、拡張子なしURLに対応するプレビューを起動します。

```bash
python tools/preview.py
# http://127.0.0.1:8765/ を開く。終了は Ctrl+C。
```

このプレビューはループバックだけで待ち受けます。HTML/CSS/JSと画像等だけを配信し、
Git情報・エージェント設定・資料原稿を配信しません。プレビュー時だけ既存のCloudflare
Analyticsスクリプトを除外し、外部通信もCSPで抑止します。公開ソースの解析設定は変更しません。
Chrome DevToolsが自動探索する `.well-known/appspecific/com.chrome.devtools.json` はCSPで
ブロックされることがあります。これはサイトのJavaScriptエラーとは別です。
単純な `python -m http.server` では拡張子なしリンクが404になるため、このプレビューを使います。

## 検証

```bash
python tools/版印を確かめる.py
```

共通CSS/JSのファイル名と内容のハッシュを検証します。追加のビルド・lint設定はありません。
PC・スマホ幅で、トップ、製品紹介、操作ガイド、FAQ、問い合わせ先を確認してください。

## 公開について（本人の明示承認後のみ）

現在の `wrangler.toml` はWorkers Static Assets構成で、`assets.directory = "./"` です。
以前のREADMEにあったPages連携の手順は現状と一致していません。
本番のビルド連携・実際の配布操作はダッシュボード等で確認が必要です。

1. 本人が差分・製品の未確認項目・画像・サポート先を確認し、公開を明示承認する。
2. バックアップを保持し、本番の対象WorkerとGit連携の有無を確認する。pushは公開を伴う可能性がある。
3. **作業フォルダー全体をそのままアップロードしない。** 公開用HTML、参照CSS/JS、参照画像、
   `_headers`を専用の配布フォルダーに選別し、非公開資料・設定・README・ツール・Git情報を除外する。
   `.gitignore`だけでWorkersの公開対象を除外できると仮定しない。
4. 承認した配布物と確認済みのデプロイ経路で公開する。配布先フォルダーとWrangler設定の対応を事前確認する。
5. 公開URLでタイトル、リンク、画像、ガイドのアンカー、問い合わせ先を再確認する。

公開は本人の明示承認がある場合のみ行います。公開用フォルダーの選別を省略しないでください。
サイト掲載やこのURLがMicrosoftの事業確認に通ることは未確認で、審査通過を保証しません。

## 構成

- `index.html` — MTKSTUDIO、NinjaCamera、その他のアプリ、事業紹介、問い合わせ
- `project-pccamera.html` — NinjaCameraの製品紹介と既存操作・サポートガイド
- `project-mihariban.html` — 見張り番の製品紹介・開発記録
- `mihariban-start.html` — 初回設定の画面ガイド
- `mihariban-use.html` — 監視・検知・設定の画面ガイド
- `mihariban-recordings.html` — 録画の再生・保存ガイド
- `mihariban-help.html` — 対応条件・トラブルシューティング
- `styles.<ハッシュ>.css` — 共通スタイル（白地とカラフルなカード）。
  内容が変わるとファイル名ごと変わる(理由は `tools/版印を確かめる.py` 参照)
- `script.<ハッシュ>.js` — 年表示・カードの動作。同上
- `tools/preview.py` — 拡張子なしURLに対応したローカルプレビュー
- `_headers` — Cloudflareへのキャッシュ指定。ハッシュ付きCSS/JSは長期キャッシュ、
  それ以外(HTML等)は毎回再検証

Projects セクションの内容（プロジェクト名・説明・リンク）は `index.html` 内の
`.specimen` を編集して差し替えてください。

## Public URL migration (2026-11-14 JST)

- Public URL: https://mtkstudio.buildlog-site.workers.dev/
- Old build-log URL redirects to the same path at mtkstudio (301).
- The initial migration used commit 5a067fa15fcec525eba2e5516f6aa78226541f92. On 2026-11-14, the user approved publishing the local MTKSTUDIO redesign and the imported NinjaCamera guide (verification build 34).
- Verified published version: 752d0e49-97ec-4838-a2c1-b52fc897fea4. Its 43 served files matched the selected local release files. The local changes have not been committed or pushed to Git.
- The old Worker Git builds are disabled to prevent overwriting redirects. The new Worker is a manual static-assets deployment; Git integration is not yet configured.
- 2026-12-20 JST: contact changed to info@mtkstudio.net and canonical/hreflang URLs to https://mtkstudio.net/. Deployed to Worker mtkstudio as version 62252308-4894-45d2-b962-cbf4d548b7a3 (59 selected files plus 3 previously public images).
- 2026-12-20 JST: company-site redesign (products-first top page, Labs, company information) deployed to Worker mtkstudio as version 6022557e-dbca-47da-b9be-27c7500dcb7d. Sample pages project-a/b/c were removed.
- 2026-12-20 JST: privacy.html / terms.html (and en/) added with footer links on every page; deployed to Worker mtkstudio as version b0893573-9626-4fba-b23f-b7a921f8e242.
- 2026-12-20 JST: Ninja Camera catch copy changed (leads with 「ノートPCのカメラだけで、今日から見張りカメラに。」 plus four selling points on the product page and top-page card); the standby main-window screenshot and guide Figure 1 were removed (figures renumbered 1–9, docs/ninja-main.png deleted). Deployed to Worker mtkstudio as version c0320939-a71a-4e4c-b247-845b4bc91bdf.
- 2026-12-24 JST: Ninja Camera audio wording corrected (recording audio is off by default; only with 「音声も録音する」 on, v0.1.32.0+, audio is recorded while monitoring and saved as AAC in the MP4) on privacy.html / project-pccamera.html and en/. Deployed to Worker mtkstudio as version ad393de9-b085-4bc8-b51b-d0d55636a4a9 (only these 4 files changed; branches terms-ninja-price and ninja-usecases not published).
- Keep future site deployments on Worker mtkstudio. Never upload a site build to build-log; it is retained for redirects.

## 英語ページ（en/）

- `en/` は `python tools/build_en.py` が日本語ページから作る。`en/` のHTMLは直接編集しない。
- 訳は `tools/en.json`（日本語の文 → 英語）。日本語の文を直すと「訳がありません」で失敗するので、訳を足してから作り直す。
- 右上のボタンは日本語側が `class="lang-switch"` のリンク。新しいページにも同じボタンを置く。
- アプリの画面は日本語のみのため、英語ページでは画面の名称を `Start (開始)` の形で併記する。
- 公開用の配布フォルダーには `en/` も入れる。

## 製品情報の確認範囲

Ninja Cameraのページは使う人向けの説明書として書いています。台数・検証版・未確認などの開発側の記録は本文に書きません。
根拠は別PCの引き継ぎ（2026-12-07、版0.1.30.0）です。9月の旧ソースを現行版の根拠として使わないでください。
スクリーンセーバー中・画面消灯中の監視継続は仕様として掲載していますが、実機での確認はまだです。結果が違えば本文を直してください。
実機試験、販売条件の確定、Microsoftへの登録・審査はサイト修正とは別の作業です。
