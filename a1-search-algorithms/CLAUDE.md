# CLAUDE.md：A-1 探索アルゴリズム 統合 Starter

Claude Code でこのディレクトリを開発するときのルール。作業前に `docs/development_status.md`・`docs/algorithm_design.md`・`docs/textbook_dependency_audit.md` を読むこと。

## ルール

- Git ルートは親のモノレポ（**公開リポジトリ**）。**他のトピックに触れない**。親 README は A1 の部分だけ。ディレクトリ名・課題名は変えない。
- **教材の正本は `scripts/build_notebook.py`**（ipynb を直接編集しない。出力を含めずにコミットする）。
- 学生実装課題（11 関数、必須 6）は **Notebook の中**。セルは「# 【学生実装課題：Level N】A1-…」で始め、関数の定義だけ。必須は選択に依存しないこと。
- **公開するコードに探索アルゴリズムの完成コードを書かない**。参照実装・誤りの例は `solutions/`（Git 管理外）。
- 授業用 Notebook（`linear_search.ipynb`・`binary_search.ipynb`）は A-1 の公開ツリー・配布物に含めない（正本は `programming-lab-algo`。教員判断）。
- 既定の N は 10 万まで。100 万は明示的な選択実験。上限なしの重い実験を書かない。実測していない数値を書かない。
- 教科書のコードを import しない・配置手順を書かない。

## 開発環境

- Python：`../c1-web-attack-detection/.venv/bin/python`（3.12.3、nbformat・nbclient・ipykernel・matplotlib）を借用。新しい venv を作らない。
- 確認の手順は `docs/teacher_guide.md`。
