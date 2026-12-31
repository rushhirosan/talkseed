# Talk Shuffle 集客分析ツール

iOS / Android のストア集客データを取得し、定義差を保ったまま JSON に集計する独立ツールです。Flutter の iOS・Android・Web 本体は変更しません。

運用に必要な Secrets は GitHub に置き、日次取得と日曜送信は GitHub Actions で行います。集計データは `data/` と Actions artifact に残します。

## できること

- iOS: App Store Connect Analytics Reports API（App ID `6760679042`）
- Android: Play Console の非公開 GCS レポート（package `com.talkseed.app`）
- 日別値、直近 7 日と前 7 日、直近 28 日と前 28 日の比較
- 欠損 / 遅延 / プライバシー閾値 / 実測ゼロ / 取得不可 の区別
- 集計 JSON を Gmail 送信専用 OAuth で送る
- 毎日取得、日曜送信、手動実行、dry-run

## 指標の扱い

### iOS

使う Standard レポート:

| レポート | 主な指標 | 確定までの目安 |
| --- | --- | --- |
| App Store Discovery and Engagement Standard | Impression、Product page の Page view、流入元、国 | 3 日 |
| App Downloads Standard | First-time Download、Redownload、流入元、国 | 2 日 |
| App Sessions Standard | Sessions、Unique Devices | 5 日 |
| App Store Installations and Deletions Standard | Install、Delete | 5 日 |

注意:

- Analytics Reports の Impression はアイコン表示で、Product Page Views を含みません。
- このツールの iOS 転換率は **独自指標** `custom_first_time_downloads_per_impressions`（First-time Download ÷ Impression）です。
- Apple 公式の Conversion Rate は `Total downloads and pre-orders ÷ unique device impressions` で、公式 Impressions は Product Page Views を含みます。Analytics Reports の Unique Counts はスライス内の値なので、公式転換率は再現せず `unavailable` にします。
- Apple の report instance は生成から **35 日で削除**されます。28 日前期間比較には最低 56 日分が必要なので、初回に `ONE_TIME_SNAPSHOT` で過去データを取り、集計データをローカルと Actions artifact に永続保存します。
- App Analytics の Date は UTC です。
- 同じ `Date` は、より新しい `processingDate` の instance で上書きします。合算しません。
- 利用系レポートは 5 ユーザー未満だと生成されないことがあります。空欄や欠落は実測ゼロにしません。
- 公式の App retention 表は Analytics Reports API に含まれません。継続の参考として Sessions を出します。
- Unique Devices はスライス内の値です。DAU そのものではありません。

公式:

- [Analytics Reports](https://developer.apple.com/documentation/analytics-reports/)（instance は 35 日で削除。履歴は ONE_TIME_SNAPSHOT）
- [Downloading Analytics Reports](https://developer.apple.com/documentation/appstoreconnectapi/downloading-analytics-reports)
- [Metric definitions](https://developer.apple.com/help/app-store-connect-analytics/reference/metrics-definitions/)
- [Data Completeness and Corrections](https://developer.apple.com/documentation/analytics-reports/data-completeness-corrections)
- [Protecting user privacy in report data](https://developer.apple.com/documentation/analytics-reports/privacy)
- [Generating Tokens for API Requests](https://developer.apple.com/documentation/appstoreconnectapi/generating-tokens-for-api-requests)

### Android

使う GCS オブジェクト:

- `stats/installs/installs_com.talkseed.app_yyyyMM_country.csv`
- `stats/store_performance/store_performance_com.talkseed.app_yyyyMM_country.csv`
- `stats/store_performance/store_performance_com.talkseed.app_yyyyMM_traffic_source.csv`

取れるもの:

- 日別 Device / User のインストールとアンインストール
- Store listing visitors / acquisitions / conversion rate（期間集計は獲得数合計 ÷ 訪問数合計。日別転換率の単純平均ではない）
- 流入元、検索語、国別

取れないもの:

- DAU / MAU。Play Console 画面にはありますが、公式の GCS 月次レポート一覧には無いので `unavailable` にします。
- `Installs on active devices` は 30 日以内に使われた端末へのインストール数で、DAU/MAU ではありません。

注意:

- CSV は UTF-16 です。
- 掲載まで通常 3〜7 日かかります。
- インストール統計の日付は Pacific Time です。iOS の UTC 日次とそのまま足しません。
- 検索語や Traffic source の `Other`、空欄はプライバシー閾値として扱います。
- 同じ object generation は再ダウンロードしません。月次ファイルは取り直して日付単位で作り直すので、再取得で加算が重複しません。

公式:

- [Download and export monthly reports](https://support.google.com/googleplay/android-developer/answer/6135870)
- [View app statistics](https://support.google.com/googleplay/android-developer/answer/139628)

## 必要な Secrets

コード、ログ、リポジトリには置きません。GitHub Actions では Secrets、ローカルでは環境変数で渡します。

| 名前 | 用途 | 使う処理 |
| --- | --- | --- |
| `ASC_ISSUER_ID` | App Store Connect Issuer ID | 日次取得 |
| `ASC_KEY_ID` | Sales and Reports ロールの Key ID | 日次取得 |
| `ASC_PRIVATE_KEY` | 上記の `.p8` 秘密鍵本文 | 日次取得 |
| `ASC_ADMIN_KEY_ID` | Admin ロールの Key ID | 初回 `bootstrap-ios` のみ |
| `ASC_ADMIN_PRIVATE_KEY` | Admin の `.p8` 秘密鍵本文 | 初回 `bootstrap-ios` のみ |
| `ASC_ADMIN_ISSUER_ID` | Admin の Issuer。省略時は `ASC_ISSUER_ID` | 初回のみ |
| `PLAY_GCS_BUCKET` | Play Console のレポート用 bucket 名 | 日次取得 |
| `PLAY_SERVICE_ACCOUNT_JSON` | Play レポート閲覧用 service account JSON 本文 | 日次取得 |
| `GMAIL_CLIENT_ID` | Gmail 送信用 OAuth クライアント ID | 週次送信 |
| `GMAIL_CLIENT_SECRET` | 同上の client secret | 週次送信 |
| `GMAIL_REFRESH_TOKEN` | `gmail.send` のみの refresh token | 週次送信 |

定期実行に Admin キーは使いません。Admin は ONGOING 要求の作成と、`stoppedDueToInactivity` からの再開だけです。

## 初回セットアップ

再発行や権限の付け直しが必要なときの手順です。日次運用では繰り返しません。

### 1. iOS

1. App Store Connect → Users and Access → Integrations で API キーを 2 本作る。
   - Admin: ONGOING 要求の作成用
   - Sales and Reports: 日次の一覧・ダウンロード用
2. 公式どおり ES256 の JWT で API を呼びます。
3. 一度だけ Admin キーで ONGOING と ONE_TIME_SNAPSHOT を要求します。初回レポートは 1〜2 日後に出ます。
4. snapshot の instance も 35 日で消えるので、生成後すぐに Sales キーで取得し、`data/` に保存します。
5. ONE_TIME_SNAPSHOT は月 1 回までです。日次取得は Sales and Reports キーだけを使います。

```bash
export ASC_ISSUER_ID=...
export ASC_ADMIN_KEY_ID=...
export ASC_ADMIN_PRIVATE_KEY="$(cat AuthKey_ADMIN.p8)"
PYTHONPATH=src python -m talk_shuffle_analytics bootstrap-ios
```

### 2. Android

1. Play Console のレポート画面で Cloud Storage URI を控える。bucket 名は `pubsite_prod_...` または `pubsite_prod_rev_...`。`gs://` や `/stats/...` は付けない。
2. Google Cloud で読み取り用の service account を作り、Play Console の Users and permissions にアカウント全体で追加する。
3. アプリ情報の表示と一括レポートのダウンロード（読み取り専用）を付ける。金融レポート権限は不要です。
4. JSON キー本文を `PLAY_SERVICE_ACCOUNT_JSON` に入れる。ファイルとしては置かない。
5. 招待直後は、権限がレポート bucket に届くまで時間がかかることがあります。

### 3. Gmail

個人の Gmail では service account 送信は使えません。送信専用 OAuth を使います。

1. Google Cloud で Gmail API を有効化する。
2. OAuth クライアント（Desktop app）を作る。
3. スコープは `https://www.googleapis.com/auth/gmail.send` のみ。
4. 同意画面の公開ステータスを確認する。
   - External + **Testing** のまま `gmail.send` を要求すると、refresh token は **7 日で失効**します。
   - 継続運用では **In production** にするか、個人利用なら **Personal** モードを使います。
   - Testing 中に発行した token は、Production に切り替えたあとも 7 日制限が残るので、切り替え後に再同意して token を取り直します。
   - `gmail.send` は sensitive scope です。Production でも未検証だと警告が出ることがあります。自分のアカウントだけで使う場合は Personal が単純です。
5. `rushhirosan@gmail.com` で同意し、refresh token を取る。
6. Google Drive 連携は不要です。
7. 送信前に継続認証を確認します。

初回認証は Desktop OAuth クライアント JSON を使います。Refresh token は画面に出さず、`data/gmail-auth/` に `0600` で書きます。このディレクトリは gitignore 済みです。

```bash
# ブラウザが開く。gmail.send だけ許可する
PYTHONPATH=src python -m talk_shuffle_analytics gmail-auth \
  --client-secrets "/path/to/client_secret_....apps.googleusercontent.com.json"

# 表示された gh コマンドで Repository secrets に登録する
gh secret set GMAIL_CLIENT_ID --repo rushhirosan/talkseed < data/gmail-auth/GMAIL_CLIENT_ID
gh secret set GMAIL_CLIENT_SECRET --repo rushhirosan/talkseed < data/gmail-auth/GMAIL_CLIENT_SECRET
gh secret set GMAIL_REFRESH_TOKEN --repo rushhirosan/talkseed < data/gmail-auth/GMAIL_REFRESH_TOKEN

# または取得と同時に登録する
PYTHONPATH=src python -m talk_shuffle_analytics gmail-auth \
  --client-secrets "/path/to/client_secret_....apps.googleusercontent.com.json" \
  --set-github-secrets

# 登録後はローカルの token ファイルを消す
rm -rf data/gmail-auth

# 送信せず継続認証を確認する
PYTHONPATH=src python -m talk_shuffle_analytics gmail-check
```

GitHub では Environment secrets ではなく、[Repository secrets](https://github.com/rushhirosan/talkseed/settings/secrets/actions) に入れます。現行 workflow は Environment を参照しません。

公式:

- [Gmail API: Send email](https://developers.google.com/workspace/gmail/api/guides/sending)
- [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app)
- [Gmail API scopes](https://developers.google.com/workspace/gmail/api/auth/scopes)
- [Using OAuth 2.0 to Access Google APIs](https://developers.google.com/identity/protocols/oauth2)（Testing の refresh token は 7 日で失効）
- [OAuth app state overview](https://developers.google.com/identity/protocols/oauth2/production-readiness/overview)
- [Manage App Audience](https://support.google.com/cloud/answer/15549945)

メール:

- From: `rushhirosan@gmail.com`
- To: `mose-rushhirosan@dotmail.com`
- Subject: `Talk Shuffle Growth YYYY-MM-DD`
- 本文: 集計 JSON のみ。API キー、認証情報、生の利用者データは入れません。

## 実行方法

```bash
cd tools/analytics
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# 模擬データで集計し、メールは送らない
PYTHONPATH=src python -m talk_shuffle_analytics --as-of 2026-12-28 run --mock --dry-run

# テスト
pytest

# 実データ取得
PYTHONPATH=src python -m talk_shuffle_analytics fetch
PYTHONPATH=src python -m talk_shuffle_analytics aggregate
PYTHONPATH=src python -m talk_shuffle_analytics send --dry-run

# 週次送信
PYTHONPATH=src python -m talk_shuffle_analytics weekly
```

出力先は `tools/analytics/data/` です。gitignore 済みです。

## GitHub Actions

`.github/workflows/talk-shuffle-analytics.yml`

- 毎日 18:00 UTC（翌 03:00 JST）: 取得と集計。メールは送らない
- 日曜 01:00 UTC（10:00 JST）: 取得・集計・送信
- 手動実行: `dry-run` / `fetch` / `weekly`

永続保存の順序:

1. 前回成功時の artifact `talk-shuffle-analytics-store` を復元する
2. cache は補助として使う
3. 実行後に `tools/analytics/data/` 全体を artifact として 90 日保存する

Apple 側の instance が 35 日で消えても、保存済みの日次集計は残します。Admin Secrets は workflow に載せていません。`bootstrap-ios` は手元で一度だけ実行します。

## エラー時の確認

| 症状 | 確認すること |
| --- | --- |
| `ONGOING レポート要求がありません` | Admin キーで `bootstrap-ios` を実行したか。初回生成の 1〜2 日待ちか |
| `stoppedDueToInactivity` | 長期間取得していない。Admin キーで再度 ONGOING を要求する |
| iOS 401 / 403 | Key ID、Issuer、`.p8`、ロール。日次に Admin を使っていないか |
| iOS の直近日が `delayed` | Discovery 3 日、Downloads 2 日、Sessions 5 日の確定待ち |
| Play 403 | service account が Play Console に招待されているか。bucket 名が Cloud Storage URI と一致しているか。招待直後なら権限反映待ちか |
| Play の最新日が数日前 | 公式どおり 3〜7 日遅れ。欠損ではなく遅延 |
| 検索語が `Other` | 閾値未満。実測ゼロではない |
| iOS の 28 日比較が欠ける | snapshot 未取得、または永続ストア未復元。`history.sufficient_for_28d_compare` を見る |
| Gmail 401 / `invalid_grant` | refresh token、client、`gmail.send`。Testing の 7 日失効、Production 切替後の再同意、パスワード変更を確認する。`gmail-check` を実行する |
| `gmail-auth` で refresh token が無い | Desktop JSON か、`prompt=consent` での再同意か。以前の許可を取り消してからやり直す |
| `gh secret set` が失敗する | `gh auth status`。登録先は Environment ではなく Repository secrets |
| メールが dry-run のまま | `weekly` を `--mock` なしで実行しているか。日次 workflow は送信しない |

ログには秘密鍵や token を出しません。失敗時は HTTP ステータスと、Secrets 名の不足だけを見ます。
