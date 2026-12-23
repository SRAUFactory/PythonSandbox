# PythonSandbox AGENTS.md

このファイルは `PythonSandbox` リポジトリ固有の開発ルールです。グローバル設定（`~/.gemini/AGENTS.md` / `GEMINI.md`）を継承し、重複は避けつつこのリポジトリでAIが誤りやすい点のみを定めます。

## 1. リポジトリ構成と参照範囲

- **ルート直下**: `README.md`、`cad_3_concepts.md`、`fizzbuzz.py`、`janken.py`、`use_llm.py`
- **3D CAD (CadQuery)**: `b_rep/`、`csg/`、`constraint/`、`feature_hierarchy/`、`ai_cad_pipeline/`（生成物として `*.step` / `*.stl` を出力）
- **GUI学習 (`reversi/`)**: `tkinter` ベースの `Reversi.py` および段階別テストスクリプト。環境構築は `reversi/README.md` を参照
- **DBサンプル (`mongodb_sample/`)**: 独立した `README.md` / `requirements.txt` / `venv/` を持つサブディレクトリ

### 読み込み・探索の除外（必要な場合のみ参照）

- `venv/`、`mongodb_sample/venv/`、`__pycache__/`、`.git/`
- 生成済みの CAD 出力ファイル（`*.step`、`*.stl`）
- 作業対象外のディレクトリ内のスクリプト

## 2. 実行環境と依存関係

- ルートに `pyproject.toml` や共通 `requirements.txt` はなく、`mongodb_sample/` のみ独自の `requirements.txt` と `venv/` を持つ。
- スクリプト実行時は、対象ディレクトリに応じた仮想環境（ルートの `venv/` または `mongodb_sample/venv/`）を確認して使用する。
- `reversi/` は macOS（Apple Silicon + `asdf` Python 3.12.13）では Homebrew の `tcl-tk@8` をリンクした Python が必要（`ModuleNotFoundError: No module named '_tkinter'` の場合、`reversi/README.md` を参照して `pip install` で解決しようとしないこと）。
- **承認なしのパッケージ追加は禁止**。追加が必要な場合は事前に確認し、`mongodb_sample/` 以外への波及範囲も示す。

## 3. セキュリティ・Git・スコープ境界

- **機密情報の直書き禁止**: APIキーやDB接続情報・シークレット（特に `use_llm.py` や `mongodb_sample/`）をコード・ログ・Markdownに直書きしない。環境変数や `.gitignore` 済みの `.env` を前提とする。
- **Git操作の禁止**: 明示的に「コミットして」「プッシュして」と指示されない限り、`git commit` / `git push` は実行しない。ローカル修正・動作確認完了の時点で停止し、結果を報告する。
- **変更規模の抑制**: 実験用サンドボックスのため、対象スクリプト以外への横断リファクタリングや過剰な抽象化は行わない。3ファイル以上または300行超の変更は着手前に計画を提示して承認を得る。

## 4. 実装・ドキュメント・検証ルール

- **事実確認**: CadQuery・PyMongo・LLM API は廃止・非互換APIが混入しやすいため、不確かな箇所は公式ドキュメントやローカルの実行結果で裏取りする。
- **ドキュメント同期**: ファイルやディレクトリを追加・削除・リネームした場合は、ルートの `README.md`（必要に応じて該当サブディレクトリの `README.md`）の構成一覧と説明を更新する。
- **動作確認**: 「コードを書いた」で完了とせず、対象スクリプトを実際に実行して動作を確認する。GUI（`tkinter`）や外部API・DB接続など自動実行できない環境依存箇所は、構文・インポートチェック等の可能な検証と未検証項目を明記して報告する。
- **回答言語**: 説明・報告は常に日本語で行う。既存ファイルのコメント言語（日本語主体）に合わせる。
