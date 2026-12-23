# Pythonで「リバーシ」を作ろう Part 1（日経ソフトウェア 2023年5月号 特集5）

## ファイル一覧

- [`window_test.py`](./window_test.py): Tkinterウィンドウ表示の基本（リスト1）
- [`canvas_test.py`](./canvas_test.py): Canvasウィジェットによる図形・テキスト描画（リスト2）
- [`event_test.py`](./event_test.py): マウスクリックイベント（`<Button-1>`）処理（リスト3）
- [`vectable_test.py`](./vectable_test.py): 8方向ベクトルテーブルと座標計算（リスト4）
- [`search_test.py`](./search_test.py): `bytearray` による盤面管理と8方向挟み判定の探索テスト（リスト5）
- [`Reversi.py`](./Reversi.py): 人対人のリバーシGUI本体（反転・パス・終了判定・アシスト機能）（リスト6）

## macOS（asdf + Homebrew）での Tkinter 導入手順

`reversi/` 内の GUI プログラムは Python 標準の `tkinter` を使用します。  
macOS で `asdf` 管理の Python を使う場合、ビルド時に Tcl/Tk が見つからないと `import tkinter` 実行時に次のエラーが発生します。

```text
ModuleNotFoundError: No module named '_tkinter'
```

以下は Apple Silicon Mac（`/opt/homebrew`）+ `asdf`（Python 3.12.13）で動作確認済みの導入手順です。

## 原因と注意点

- `tkinter` の実体（C 拡張モジュール `_tkinter`）は `pip install` で後から追加できず、Python のビルド時に Tcl/Tk をリンクする必要があります。
- Homebrew の `tcl-tk` は 9.0 系のため、Python 3.12 系では **`tcl-tk@8`（8.6 系）** を使用します。
- Python 3.11 以降では configure オプション `--with-tcltk-includes` / `--with-tcltk-libs` が廃止されています。代わりに環境変数 **`TCLTK_CFLAGS` と `TCLTK_LIBS`** を渡します。

## 導入手順

### 1. Homebrew で `tcl-tk@8` をインストールする

```zsh
brew install tcl-tk@8
```

確認：

```zsh
ls -d /opt/homebrew/opt/tcl-tk@8
```

### 2. 環境変数を指定して Python を再インストールする

既存の環境に `pip` パッケージが入っている場合は、先に `pip freeze > ~/requirements_backup.txt` で控えておきます。

```zsh
asdf uninstall python 3.12.13
TCLTK_CFLAGS="-I/opt/homebrew/opt/tcl-tk@8/include -I/opt/homebrew/opt/tcl-tk@8/include/tcl-tk" \
TCLTK_LIBS="-L/opt/homebrew/opt/tcl-tk@8/lib -ltcl8.6 -ltk8.6" \
asdf install python 3.12.13
```

### 3. 動作確認

`_tkinter` モジュールの読み込みとテストウィンドウの起動を確認します。

```zsh
python -c "import _tkinter; print(_tkinter.__file__)"
python -m tkinter
```

1行目で `.so` ファイルのパスが表示され、2行目で "Click me!" ボタン付きのウィンドウが開けば導入完了です。

### 4. リバーシを起動する

```zsh
cd ~/Documents/GitHub/PythonSandbox/reversi
python Reversi.py
```

各ステップのテストスクリプト（`window_test.py`, `canvas_test.py`, `event_test.py`, `vectable_test.py`, `search_test.py`）も同様に `python <ファイル名>` で実行できます。

## 今後も `asdf install` 時に自動で Tkinter を有効にする設定（任意）

`~/.zshrc` に以下を追記し、`source ~/.zshrc` で反映しておくと、以降 `asdf install python` を実行する際に環境変数を毎回指定せずに済みます。

```zsh
if command -v brew >/dev/null 2>&1 && [ -d "$(brew --prefix tcl-tk@8 2>/dev/null)" ]; then
  TCLTK_PREFIX="$(brew --prefix tcl-tk@8)"
  export TCLTK_CFLAGS="-I$TCLTK_PREFIX/include -I$TCLTK_PREFIX/include/tcl-tk"
  export TCLTK_LIBS="-L$TCLTK_PREFIX/lib -ltcl8.6 -ltk8.6"
fi
```

※既存の `venv/` を使用している場合は、Python 再インストール後に仮想環境を作り直してください。

## 代替手段（`asdf` の Python を再ビルドしない場合）

一時的な動作確認だけであれば、Homebrew の `python-tk@3.12` を入れて `/opt/homebrew/bin/python3.12` で実行する方法もあります。

```zsh
brew install python-tk@3.12
/opt/homebrew/bin/python3.12 Reversi.py
```
