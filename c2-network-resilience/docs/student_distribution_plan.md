# C-2 学生配布の方法

| 方法 | 内容 |
| --- | --- |
| GitHub | モノレポの `c2-network-resilience/`。学生は clone して、このフォルダを VS Code で開く |
| LMS | `dist/c2-network-resilience-starter.zip`（`scripts/build_student_package.py` で作る。Git 管理外） |

ZIP の中身（許可リスト方式、45 ファイル）：README・TASKS・requirements・Notebook・`netdata.py`・`netviz.py`・`netcheck.py`・`netbench.py`、
`data/`（説明 3 ＋ Tiny 18 ＋ Small 8 の CSV）、`tests/`（学生向けのテスト 5 ＋ 期待値の JSON）、学生用の `.gitignore`。
含めないもの：`solutions/`、`scripts/`、`docs/`、`legacy/`（旧教材）、`CLAUDE.md`、`tests/test_student_package.py`、教科書コード、仮想環境、キャッシュ。

作り直し：`python3 scripts/build_student_package.py --force`（同じ内容なら同じ SHA-256）。作った後に、リポジトリの外に展開して unittest と Notebook を実行すること。
