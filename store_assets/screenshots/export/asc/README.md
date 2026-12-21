# App Store Connect 提出用スクリーンショット（2.3.4）

生成日: 2026-11-26  
日英ともマーケ枠付き JPEG（アルファなし）。

## 並び（1→6）

| # | JA キャッチ | EN キャッチ | 中身 |
|---|-------------|-------------|------|
| 01 | 会話のきっかけが決まる | A conversation starter is set. | モード選択 |
| 02 | お題をサイコロで即決定 | Pick a topic with 3D dice. | 3Dサイコロ |
| 03 | 1on1のきっかけに | Prompts for 1:1s. | 1on1の型選択 |
| 04 | チームのアイスブレイクに | Icebreakers for teams. | グループ |
| 05 | アカウント登録不要。履歴は端末だけ | No account. On-device history. | 履歴 |
| 06 | 人数とタイマーで進行 | Players and timer ready to go. | セッション設定 |

## アップロード先

```
iphone/1320x2868/{ja,en}/   ← iPhone 6.9" 用（優先）
iphone/1284x2778/{ja,en}/   ← iPhone 6.5"
iphone/1206x2622/{ja,en}/
iphone/1125x2436/{ja,en}/
ipad/2064x2752/{ja,en}/     ← 13" iPad
ipad/2048x2732/{ja,en}/     ← 12.9" iPad Pro
```

ASC の各サイズ枠に、該当フォルダの `01.jpg`〜`06.jpg` を順にドロップ。

## Universal クリエイティブ（ヘッダ／検索結果）

```
creative/universal-ja.png   # 5244×2950・RGB PNG・透過なし
creative/universal-en.png
```

ASC「ヘッダと検索結果」にアップロードし、可能なら **ヘッダアセットを検索結果でも使う**。

再生成: `npm run export:universal`

## 再生成

```bash
cd store_assets/app-store-screenshots-editor
./scripts/sync-source-screenshots.sh
npm run export:asc          # iPhone 日英
npm run export:asc:ipad     # iPad 日英
npm run export:universal    # ヘッダ／検索 Universal
```
