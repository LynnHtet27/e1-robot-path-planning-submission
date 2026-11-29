# CLAUDE.md：C-2 Network Resilience 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に次を読むこと。

1. `CLAUDE.md`（このファイル）
2. `docs/development_status.md`（状況と残っていること）
3. `docs/algorithm_design.md`（隣接リストの約束、関数の仕様、指標、設計上の判断）
4. `docs/textbook_dependency_audit.md`（既存教材の監査・RQ の対応・旧 .py の移行先）

## 目的

プログラミング演習Ⅰ（AI システム学科、Python 初学者）のチーム課題 C-2「サイバー攻撃・障害に強いネットワーク構造の設計」の自己完結型・統合 Notebook Starter。
グラフ・BFS・DFS・連結成分・障害シミュレーション・回復を、教科書コードなしで学ぶ。C-1（攻撃検出）と混同しない。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**（C-1・F-1・B-1 は読み取り専用の参照対象）。親 README は C2 の部分だけ変更する。
- ディレクトリ名・課題名は変えない。旧教材（教科書依存・完成コード）は 2026-11-30 に削除した（初回コミット `7e2966d` の `c2-network-resilience/` から復元できる。`docs/teacher_guide.md`）。
- **教材の正本は `scripts/build_notebook.py`**。ipynb を直接編集しない（再生成し、出力を含めずにコミットする）。
- 学生実装課題（19 関数、**必須 14**：Level 1 の 10 ＋ Level 2 の random_failure_order・degree_attack_order・resilience_metrics・node_failure_curve。選択 5）は **Notebook の中**。必須の関数・実験が選択の関数に依存しないこと（`run_reference_check.py` の 2b で確認）。セルは「# 【学生実装課題：Level N】C2-…」で始め、関数の定義だけを書く（`tests/notebook_tasks.py` がこのセルだけを実行してテストする）。
- 学生用ファイル（Notebook・README・TASKS・tests・netdata などの教員提供モジュール）に完成解答を書かない。
  **公開テストに隣接リストを作るコードなどを書かない**：期待値は `tests/data/expected_graphs.json`（NetworkX で作成、`scripts/build_test_expectations.py`）か手計算の値を使う。
- 参照実装・誤りの例は `solutions/`（Git 管理外）。動作確認は `netcheck.check`（NotImplementedError だけを [未実装]、引数の書き換えは [NG]）。
- 実験は必ず小さく（Run All は数秒）。図は 300 ノードまで、Benchmark は 20,000 ノードまで。実測していない数値を書かない。
- データはすべて合成。実在のネットワークと説明しない。BA 型を次数分布の確認なしに「スケールフリー」と断定しない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- NetworkX は教員の検証用だけ（期待値の生成）。スクラッチ領域に `pip install --target` して `PYTHONPATH` で使った。学生の requirements には入れない。
- 確認の手順（c2-network-resilience で）：`<python> scripts/build_notebook.py` → `<python> -m unittest discover -s tests`
  → `<python> scripts/run_reference_check.py --notebook`（未実装・参照実装・親フォルダから・誤りの例 16 種類、約 2 分）
  → `python3 scripts/build_student_package.py --force`。
- データを作り直したら `scripts/generate_datasets.py` → `scripts/build_test_expectations.py`（NetworkX）→ `data/data_dictionary.md` の数を確認。
