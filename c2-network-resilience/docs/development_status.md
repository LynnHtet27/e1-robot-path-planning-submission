# C-2 開発状況

| 項目 | 状況 |
| --- | --- |
| ブランチ | `feature/c2-integrated-starter`（main `1e4b62a` から） |
| Phase 0 監査 | 完了（`docs/textbook_dependency_audit.md`） |
| Phase 1 基盤とデータ | 完了（`netdata.py`・`netviz.py`・`netcheck.py`・`netbench.py`、Tiny 9・Small 4、`tests/test_tools.py`） |
| Phase 2 Notebook | 完了（140 セル、学生実装 19 関数、動作確認 12 か所） |
| Phase 3 検証 | 完了（参照実装、誤りの例 16 種類、`docs/educational_validation_report.md`） |
| Phase 4 配布物・文書 | 完了（README・TASKS・ZIP・親 README の C2 部分） |
| push・PR・main へのマージ | **未実施**（教員の確認後） |

## 残っていること（教員の判断・確認が必要）

1. Windows ネイティブ・Python 3.13 での確認、VS Code での Notebook の操作の確認（未検証）。Python 3.14・Google Colab も未検証。
2. TASKS.md・README の【教員記入】。
3. 公開履歴（`7e2966d`）と `legacy/` にある完成コードの扱い（履歴は書き換えていない）。
4. 親 README の難易度表の C2 の★（BFS・DFS などが学生実装になったため、実装難易度の見直し）。
5. `legacy/` とローカルの教科書コード（Git 管理外）の削除の判断。
6. 学生による試行（作業時間・難易度）。公開ネットワークデータの追加（今回は使っていない）。

## 再開するとき

`CLAUDE.md` → このファイル → `docs/algorithm_design.md`。
