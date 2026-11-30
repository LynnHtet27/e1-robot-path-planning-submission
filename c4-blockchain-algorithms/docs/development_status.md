# C-4 開発状況

| 項目 | 状況 |
| --- | --- |
| ブランチ | `feature/c4-integrated-starter`（main `14b30d5` から） |
| Phase 0 監査 | 完了（`docs/textbook_dependency_audit.md`）。教科書への依存はなかった |
| Phase 1 基本設計 | 完了（`bcdata.py`・`bcviz.py`・`bccheck.py`・`bcbench.py`、データ仕様、テスト） |
| Phase 2 Notebook | 完了（第0〜9章、17 関数：必須 12・選択 5） |
| Phase 3 データ・検証 | 完了（Tiny 18 ファイル、参照実装、誤りの例 18 種類、必須だけの検証） |
| Phase 4 文書・配布物 | 完了（README・TASKS・教員用文書・ZIP・親 README の C4 部分） |
| push・PR・main へのマージ | **未実施**（教員の確認待ち） |

## 教員の判断が必要なこと

1. 親 README の難易度表の C4 の★（現在 概念 ★★★・実装 ★★・総合 ★★★）。必須が 12 関数（PoW を含む）になったため、実装難易度を ★★★ にすることを推奨（今回は変更していない）。
2. 必須の範囲：既存の Core を尊重して Merkle Root を必須に残した（方針案では選択）。必須を減らす場合の候補は L2-4 `merkle_root` または L1-8 `rehash_from`。
3. TASKS.md・README の【教員記入】（全トピック共通の方針で後日）。
4. 公開履歴（`7e2966d`）の完成コードの扱い（履歴は書き換えない）。
5. 未検証：Windows ネイティブでの Notebook、Python 3.13・3.14、VS Code での操作、Colab、学生による試行。

## 再開するとき

`CLAUDE.md` → このファイル → `docs/algorithm_design.md`。
