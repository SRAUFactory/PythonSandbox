# PythonSandbox

Personal sandbox repository for Python experimentation and learning.

## ディレクトリ構成とコンテンツ一覧

```text
PythonSandbox/
├── README.md
├── cad_3_concepts.md
├── venv/
├── b_rep/
│   └── b_rep.py
├── csg/
│   ├── csg_demo.py
│   └── output_csg.step
├── constraint/
│   ├── constraint_demo.py
│   └── output_constraint.step
├── feature_hierarchy/
│   ├── feature_hierarchy_demo.py
│   └── output_feature_hierarchy.step
├── ai_cad_pipeline/
│   ├── ai_cad_pipeline_demo.py
│   ├── output_raw_ai.step
│   ├── output_raw_ai.stl
│   ├── output_refined_ai.step
│   └── output_refined_ai.stl
├── mongodb_sample/
├── reversi/
│   ├── README.md
│   ├── window_test.py
│   ├── canvas_test.py
│   ├── event_test.py
│   ├── vectable_test.py
│   ├── search_test.py
│   └── Reversi.py
├── source_follower/
│   ├── requirements.txt
│   ├── source_follower.py
│   └── output_waveform.png
├── photo_editor/
│   ├── photo_editor.py
│   ├── samples/
│   └── outputs/  # 実行時に自動生成（.gitignore対象）
├── pybullet_sim/
│   ├── README.md
│   ├── requirements.txt
│   ├── start.py
│   ├── racecar_teleop.py
│   └── inverted_pendulum_pid.py
├── janken.py
├── fizzbuzz.py
└── use_llm.py
```

### 3D CADプログラミング (CadQuery)
- 📘 **[CADの3大概念およびAIコード生成パイプラインの解説と実装](./cad_3_concepts.md)**
  - [`b_rep/b_rep.py`](./b_rep/b_rep.py): B-Rep（境界表現）の基本構造（面・辺・頂点）アクセス
  - [`csg/csg_demo.py`](./csg/csg_demo.py): 基本立体の集合演算（和・差・積）とバルブボディ構築
  - [`constraint/constraint_demo.py`](./constraint/constraint_demo.py): 2D/3D拘束とパラメータ可変配管フランジ設計
  - [`feature_hierarchy/feature_hierarchy_demo.py`](./feature_hierarchy/feature_hierarchy_demo.py): フィーチャー加工履歴と順序依存性の検証
  - [`ai_cad_pipeline/ai_cad_pipeline_demo.py`](./ai_cad_pipeline/ai_cad_pipeline_demo.py): CADCoder（Vision-AI）が生成したコードの受領と、パラメータ・公差・DfAM面取り補正パイプライン

### アルゴリズムと改良テクニック（日経ソフトウェア 2023年5月号 連載）
- [`janken.py`](./janken.py): if分岐をなくすじゃんけん勝敗判定アルゴリズム（`(user - computer + 3) % 3`）
- [`fizzbuzz.py`](./fizzbuzz.py): if分岐をなくすFizzBuzzアルゴリズム（剰余・整数除算と書式指定文字列によるインデックスマッピング）

### Pythonで「リバーシ」を作ろう Part 1（日経ソフトウェア 2023年5月号 特集5）
- 📘 [`reversi/README.md`](./reversi/README.md)

### アナログ回路シミュレーション (PySpice / ngspice)
- [`source_follower/source_follower.py`](./source_follower/source_follower.py): MOSFET ソースフォロワ回路の過渡解析シミュレーションと入出力波形グラフ出力（[`requirements.txt`](./source_follower/requirements.txt) / `output_waveform.png`）

### Pythonで写真加工プログラムを作ろう（日経ソフトウェア 2023年5月号 特集6）
- [`photo_editor/photo_editor.py`](./photo_editor/photo_editor.py): p.096〜p.111 のリスト1〜13（左右反転、波状旗変形・逆写像、モノクロ、明度加算、ガンマ補正、HSV変換［レトロ/ビビッド/セピア］、暖色/寒色フィルタとNumPy高速化、多重露光、ノイズ付加、平滑化フィルタ・モーションブラー）を一括実装。サンプル画像がない場合は `samples/` に自動生成し、結果を `outputs/`（`.gitignore` 対象）に保存

### 『PyBullet』でロボットシミュレーション（日経クロステック連載）
- 📘 [`pybullet_sim/README.md`](./pybullet_sim/README.md): macOS 向けの PyBullet 環境構築手順（`CFLAGS="-Dfdopen=fdopen"` 回避策含む）と各回の実行方法（[`requirements.txt`](./pybullet_sim/requirements.txt)）
  - [`pybullet_sim/start.py`](./pybullet_sim/start.py): 第1回（Issue #11）GUI 接続・5 秒待機・切断を行う最小プログラム
  - [`pybullet_sim/racecar_teleop.py`](./pybullet_sim/racecar_teleop.py): 第2回（Issue #12）`racecar/racecar.urdf` の後輪駆動・キーボード操縦サンプル（`WASD`/矢印キー操作、`ESC`/`q` 終了）
  - [`pybullet_sim/inverted_pendulum_pid.py`](./pybullet_sim/inverted_pendulum_pid.py): 第3回（Issue #13）`cartpole.urdf` の PID 制御による倒立振子サンプル（外乱復帰・台車位置フィードバック付き）

### その他
- [`use_llm.py`](./use_llm.py): LLM API試作スクリプト
- `mongodb_sample/`: MongoDB / PyMongo 接続サンプル
