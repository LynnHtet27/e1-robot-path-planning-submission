# C-4 学生配布の方法

| 方法 | 内容 |
| --- | --- |
| GitHub | モノレポの `c4-blockchain-algorithms/` を clone して、このフォルダを VS Code で開く |
| LMS | `dist/c4-blockchain-starter.zip`（許可リスト方式。Git 管理外） |
| チームのリポジトリ | ZIP の中身（`c4-blockchain-starter/`）を新しいリポジトリの最初のコミットにする。学生用の `.gitignore` が入っている（`.venv/`・`results/` などを除外） |

ZIP に含めるもの：README・TASKS・requirements・Notebook・`bcdata.py`・`bcviz.py`・`bccheck.py`・`bcbench.py`・`data/`（説明 3 ＋ Tiny の JSON 18）・`tests/`（学生向け 6 本と読み込み用）・学生用 `.gitignore`。
含めないもの：`solutions/`、`scripts/`、`docs/`、`CLAUDE.md`、`tests/test_student_package.py`、旧教材、教科書コード、仮想環境、キャッシュ、実行結果。

**更新するとき**：配布後に教材を直した場合、学生の Notebook には実装が入っているので、Notebook を上書き配布しない。
直したのが教員提供の `.py`・データ・テストだけなら、それらのファイルだけを配る。Notebook を直したときは、変更点を説明して、学生が自分で反映する。
`python3 scripts/build_student_package.py --force` は、同じ内容なら同じ SHA-256 の ZIP を作る。
