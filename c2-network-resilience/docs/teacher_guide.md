# C-2 教員用ガイド

## 1. 教員用ファイル

| ファイル | 内容 | Git |
| --- | --- | --- |
| `solutions/reference_solutions.py` | 19 関数の参照実装（Notebook のセルと差し替えて検証） | **管理外** |
| `solutions/student_mistakes.py` | 誤りの例 16 種類 | **管理外** |
| `scripts/build_notebook.py` | Notebook の正本（ipynb は直接編集しない） | 管理 |
| `scripts/generate_datasets.py` | Tiny・Small の合成データ | 管理 |
| `scripts/build_test_expectations.py` | テストの期待値（NetworkX が必要） | 管理 |
| `scripts/build_student_package.py` | 配布物の生成と検査 | 管理 |
| `scripts/run_reference_check.py` | 未実装・参照実装・親フォルダ・誤りの例の検証（solutions/ が必要） | 管理 |
| `legacy/` | 改訂前の教材（教科書依存・完成コード） | 管理（削除は教員の判断） |

## 2. 授業での進め方の例（設計上の目安）

| 回 | 内容 |
| --- | --- |
| 1 | 環境構築（Interpreter と Kernel の違い）、第0〜2章 |
| 2 | 第3章（隣接リスト・次数）、第4章前半（キューとスタック、BFS） |
| 3 | 第4章後半（DFS・連結成分）、第5章前半（除去・指標） |
| 4 | 第5章後半（障害の順番・曲線・エッジ障害）、第6章（構造の比較） |
| 5 | 第8章（Benchmark）、第7・9章（Level 3・独自開発の企画） |
| 6 以降 | Level 3・独自開発・発表準備 |

授業の回数・時間は【教員記入】。

## 3. よくある質問

- **テストと Notebook の結果が違う**：テストは保存された Notebook を読む。保存（Ctrl+S）を案内する。
- **Kernel 再起動後に NameError**：学生実装課題のセルを実行し直していない。「すべて実行」。
- **[未実装] と [エラー] の違い**：未実装は NotImplementedError だけ。ほかの例外は隠さない。
- **公開履歴の完成コード**：`legacy/` と初回コミットに、改訂前の DFS・BFS・連結成分などの完成コードがある（関数名・形は新しい課題と違う）。評価では理解・説明・テスト・実験・独自開発を重視することを推奨。

## 4. 教員が決めること

提出期限、発表日、配点、評価基準、提出形式、生成 AI の利用ルール（TASKS.md 1 章、README 13 章）。
Level 2 をすべて必須にするか（現在は L2-2b だけ選択）。親 README の難易度表の C2 の★（実装難易度 ★★☆☆☆）を見直すか。
`legacy/` とローカルの教科書コード（`textbook/fixed_queue.py`・`fixed_stack.py`、Git 管理外）を削除するか。
