# Auto Clicker Sushi 🍣

マウスボタンを自動連打するWindowsデスクトップアプリケーションです。

![スクリーンショット](doc/screenshot.png)

## 特徴

- **ホットキー対応**: F1〜F12キーで連打の開始/停止
- **左右クリック対応**: 左クリック・右クリックを選択可能
- **カウントダウン機能**: 指定秒数後に連打開始
- **詳細設定**: クリック間隔・押下時間をミリ秒単位で調整
- **常に手前に表示**: 他のウィンドウの上に表示可能
- **設定の自動保存**: INIファイルに設定を保存

## 動作環境

- Windows 10 / 11
- Python 3.8以上（開発時）

## インストール

### 方法1: EXE版を使用（推奨）

1. [Releases](../../releases) から最新のZIPファイルをダウンロード
2. 解凍して `auto_clicker_sushi.exe` を実行

### 方法2: ソースから実行

```bash
# 依存パッケージをインストール
pip install pynput

# 実行
python auto_clicker.py
```

### 方法3: 自分でビルド

```bash
# 依存パッケージをインストール
pip install pynput pyinstaller

# ビルド（build.batをダブルクリックでも可）
pyinstaller --onefile --windowed --name "auto_clicker_sushi" auto_clicker.py
```

## 使い方

1. アプリを起動
2. 必要に応じて設定を変更
3. **F8キー**（またはトリガーキー）を押して連打開始
4. もう一度同じキーを押して連打停止

## 設定項目

| 項目 | 説明 | デフォルト |
|------|------|------------|
| トリガーキー | 連打の開始/停止に使うキー | F8 |
| クリックボタン | 連打するマウスボタン | left（左クリック） |
| クリック間隔 (ms) | クリック同士の間隔（ミリ秒） | 100 |
| 押下時間 (ms) | ボタンを押してから離すまでの時間 | 0（即座に離す） |
| 開始時間 (秒) | カウントダウン後に連打開始 | 3 |
| 常に手前に表示 | ウィンドウを最前面に固定 | OFF |

## 設定ファイル

設定は `auto_clicker.ini` に自動保存されます。

```ini
[Settings]
trigger_key = f8
mouse_button = left
click_interval = 100
press_duration = 0
start_delay = 3
always_on_top = 0
```

## ファイル構成

```
auto_clicker/
├── auto_clicker.py      # メインスクリプト
├── build.bat            # EXE生成用バッチファイル
├── requirements.txt     # 依存パッケージ一覧
├── README.md            # このファイル
├── README.txt           # パッケージ用説明書
├── .gitignore           # Git除外設定
└── doc/
    └── screenshot.png   # スクリーンショット
```

## 注意事項

- 本ツールの使用は自己責任でお願いします
- オンラインゲーム等での使用は規約違反となる場合があります
- 連打中はマウス操作が困難になります。トリガーキーで停止してください

## ライセンス

MIT License

## 更新履歴

### v1.0.0 (2025/12/12)
- 初回リリース
