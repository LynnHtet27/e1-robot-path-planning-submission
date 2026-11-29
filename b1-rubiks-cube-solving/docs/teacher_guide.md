# B-1 教員用ガイド

## 1. 配布の方法

| 方法 | 内容 |
| --- | --- |
| GitHub | モノレポの `b1-rubiks-cube-solving/` をそのまま使う（`docs/`・`scripts/`・`CLAUDE.md` は教員用だが、学生が見ても問題ない内容） |
| LMS | `dist/b1-rubiks-cube-starter.zip`（許可リスト方式で作った 19 ファイル。教員用ファイル・参照実装は含まない） |

ZIP の作り直し（b1-rubiks-cube-solving で）:

```bash
python3 scripts/build_student_package.py --force
```

## 2. 教員用ファイル（Git 管理外のものを含む）

| ファイル | 内容 | Git |
| --- | --- | --- |
| `solutions/search.py` | Level 1・2 の参照実装（8 関数） | **管理外** |
| `solutions/student_mistakes.py` | 誤りの例 15 種類と、練習 3 か所の参照解答 | **管理外** |
| `scripts/build_notebook.py` | Notebook のマスター（ipynb を直接編集しない） | 管理 |
| `scripts/build_scramble_cases.py` | `data/scramble_cases.json` の生成（最短手数は参照実装で確認） | 管理 |
| `scripts/build_student_package.py` | 配布物の生成と検査 | 管理 |
| `scripts/run_reference_check.py` | 未実装・参照実装・誤りの例での検証 | 管理（実行には solutions/ が必要） |

`solutions/` は Git 管理外なので、教員の PC 以外では検証スクリプトの一部が動かない。バックアップは別途取ってください。

## 3. 授業での進め方の例

| 回 | 内容 |
| --- | --- |
| 1 | 第0〜4章（Level 0）。環境構築、回転の予測問題、グラフとの対応 |
| 2 | 第5章前半（L1-1〜L1-4a）。set・dict のキー、キューとスタックの復習 |
| 3 | 第5章後半（BFS）。BFS の手順と最短性、制限の意味 |
| 4 | 第6章（DFS・状態数、双方向 BFS は希望チーム） |
| 5 | 第7〜8章（実験と理論）、第9章の企画 |
| 6 以降 | Level 3・独自開発・発表準備 |

授業時間・回数は【教員記入】。上は設計上の目安です。

## 4. よくある質問への対応

- **`[未実装]` と `[エラー]` の違い**：未実装は `NotImplementedError` だけ。それ以外の例外は `[エラー]` として種類とメッセージを表示し、隠さない。
- **DFS の `visited` が BFS とあまり変わらない**：仕様で `best_depth` を使っているため。探索候補（`max_frontier`）の違いを見るよう案内する。
- **5 手以上が解けない**：既定の制限で `node_limit` になる。制限を上げる前にメモリを確認させる。双方向 BFS なら 5〜6 手も解ける。
- **公開履歴の BFS**：初回コミット `7e2966d` の `search.py` に 2×2×2 版 BFS の完成実装がある。履歴は書き換えない。評価では、コードの理解・説明・テスト・性能評価・独自開発を重視する（教員判断、2026-11-30）。

## 5. 教員が決めること

提出期限、発表日、配点、評価基準、提出形式、生成 AI の利用ルール（TASKS.md 1 章、README 14 章の【教員記入】）。
双方向 BFS は Level 2 の選択課題のままとする（教員判断、2026-11-30）。
