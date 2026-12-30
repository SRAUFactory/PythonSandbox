# PyBullet ロボットシミュレーション（macOS 向け環境手順）

日経クロステック連載「『PyBullet』でロボットシミュレーション」（著者：松原拓也氏）のサンプルコードと、macOS 向けの環境構築手順をまとめたディレクトリです。

> **元記事との差異について**: 元記事は Windows 向けの環境手順を想定しています。本 README では macOS（Apple Silicon / arm64）でのソースビルド手順と回避策を記載しています。

## 構成

```text
pybullet_sim/
├── README.md
├── requirements.txt
├── start.py          # 第1回（Issue #11）: 最小のGUI起動プログラム
└── venv/             # 専用仮想環境（.gitignore 対象）
```

## 検証済み環境

- **OS**: macOS 26.7.5 (`arm64` / Apple Silicon)
- **Python**: 3.14.6（Homebrew）
- **PyBullet**: `3.2.7`（`requirements.txt` で固定）

## セットアップ手順（macOS）

### 1. Xcode Command Line Tools の確認

PyPI の `pybullet==3.2.7` には macOS 向け wheel が配布されていないため、インストール時に C/C++ のソースビルドが必要です。コンパイラ（`clang`）が未導入の場合は以下を実行してください。

```bash
xcode-select --install
```

### 2. 専用仮想環境の作成と有効化

リポジトリルートから実行します。

```bash
cd pybullet_sim
python3 -m venv venv
source venv/bin/activate
```

### 3. `pybullet` のインストール

macOS の新しい SDK 環境では、PyBullet 同梱 zlib の `fdopen` マクロがシステムヘッダ（`_stdio.h`）と衝突し、通常の `pip install -r requirements.txt` が失敗します（[bullet3#4607](https://github.com/bulletphysics/bullet3/issues/4607)）。

以下の環境変数（`CFLAGS`）を付与してインストールしてください。

```bash
CFLAGS="-Dfdopen=fdopen" pip install --no-cache-dir -r requirements.txt
```

> **補足**: `CFLAGS="-Dfdopen=fdopen"` を付けても失敗する場合は、`python3.12` など別バージョンの Python や `conda-forge` の利用を検討してください。

## 実行方法

### 第1回: `start.py`（最小構成）

物理サーバーへ GUI モードで接続し、5 秒待機してから切断する最小プログラムです。

```bash
source venv/bin/activate
python start.py
```

ウィンドウが表示されたら、画面中央にある 3 本の線の交点が原点 `(0, 0, 0)` です。
- **赤色**: X 軸
- **緑色**: Y 軸
- **青色**: Z 軸

## 関連 Issue（連載予定）

- `#11`（第1回）: 環境構築と `start.py`
- `#12`（第2回）: クルマロボットの表示とキーボード操縦（予定）
- `#13`（第3回）: PID制御による倒立振子（予定）
- `#14`（第4回）: 四足歩行ロボットの「しゃがむ」動作制御（予定）
- `#10`（第5回）: 四足歩行ロボットの歩行シミュレーション（予定）
