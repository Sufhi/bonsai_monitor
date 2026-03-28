# 盆栽スマート見守りシステム (Bonsai Monitor)

Raspberry Piとカメラモジュールを使用し、毎日の盆栽（睡蓮木）の成長を自動撮影・AI分析してDiscordへ通知するスマート観測システムです。

## 概要

* **自動撮影**: 毎日決まった時間（cron等）に盆栽の写真を自動撮影します。
* **AI分析**: Google Gemini API（モデル: `gemini-2.5-flash`）を利用し、「昨日」と「今日」の写真を比較して、盆栽の成長具合や水枯れの兆候を分析します。睡蓮木（スイレンボク）の育成に特化したプロンプトで健康状態を確認します。
* **Discord通知**: 当日の写真とAIのアドバイスレポートを、Discordの指定チャンネル（Webhook）へ毎日お届けします。
* **ローカル容量管理**: Raspberry PiのSDカードがパンクしないよう、古い画像は自動的に削除されるエコ設計です。

## 必要なハードウェア・環境

* Raspberry Pi 3/4 等 (Raspberry Pi OS Bookworm/Bullseye対応)
* Raspberry Pi用カメラモジュール (旧式の `p5v04a` も含む `rpicam-still`, `libcamera-still`, `raspistill` に自動対応)
* Python 3.x
* 盆栽（当プロジェクトでは「睡蓮木」を想定）

## セットアップ手順

1. **リポジトリの複製 (または配置)**
   このリポジトリ全体をRaspberry Piの任意のディレクトリ（例: `/home/pi/bonsai_monitor`）に配置します。

2. **依存ライブラリのインストール**
   ```bash
   pip3 install -r requirements.txt
   ```
   *(※ 仮想環境 `venv` を作成した中でのインストールを推奨します)*

3. **設定ファイル (`config.json`) の準備**
   `config.json` をルートディレクトリに作成（または編集）し、以下の設定を行います。
   ```json
   {
     "GEMINI_API_KEY": "取得したGoogle GeminiのAPIキー",
     "DISCORD_WEBHOOK_URL": "DiscordチャンネルのWebhook URL",
     "IMAGES_DIR": "images",
     "TEMP_DIR": "temp",
     "MAX_LOCAL_DAYS": 7,
     "FLIP_HORIZONTAL": true,
     "FLIP_VERTICAL": true
   }
   ```
   * `FLIP_HORIZONTAL`, `FLIP_VERTICAL` を `true` にすると、設置環境に合わせてカメラ画像を反転できます。

## 実行方法

### 手動でのテスト実行

カメラを盆栽に向け、プロジェクトのルートディレクトリで以下のコマンドを実行します。

```bash
python3 main.py
```
成功すると撮影が行われ、Discordへ通知が飛びます。

### 自動化 (cron)

毎日自動で実行させるには、Linuxの `cron` にスケジュールを登録します。
`crontab -e` コマンドでエディタを開き、以下のように追記します。  
（例：毎日 朝7時 に実行し、仮想環境を使用している場合）

```text
0 7 * * * cd /home/（ユーザー名）/bonsai_monitor && /home/（ユーザー名）/bonsai_monitor/venv/bin/python main.py >> logs/cron.log 2>&1
```

## アーキテクチャとディレクトリ構造

高い保守性と拡張性のため、機能ごとにモジュール（責任分離）されています。

```text
bonsai_monitor/
  ├── main.py              # 全体を統括するオーケストレーター
  ├── config.json          # 機密情報・設定（Git管理外）
  ├── requirements.txt     # 依存ライブラリ一覧
  ├── README.md            # 本ドキュメント
  ├── modules/
  │   ├── camera.py        # 撮影機能 (rpicam, libcamera, raspistill対応)
  │   ├── image_utils.py   # 画像リサイズ(通信節約)や古いファイルの削除
  │   ├── gemini_api.py    # AIによる画像比較とレポート生成
  │   └── discord_bot.py   # Webhook経由での通知機能
```

## 将来の拡張予定 (Future Ideas)
* Google Drive連携による高画質オリジナルの永久バックアップ
* 土壌水分センサー連携による、朝の時間を待たない「緊急水枯れアラート」
* など、家族で楽しめるシステムとして随時拡張可能。
