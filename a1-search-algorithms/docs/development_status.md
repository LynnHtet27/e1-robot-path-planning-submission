# A-1 開発状況

| 項目 | 状態 |
| --- | --- |
| 版 | v1.0（ローカルのブランチ `feature/a1-integrated-starter`。push・PR・main へのマージはしていない） |
| Notebook | `A1_search_algorithms_starter.ipynb`（`scripts/build_notebook.py` で生成） |
| 学生実装課題 | 11 関数（必須 6・選択 5） |
| 授業用 Notebook | `linear_search.ipynb`・`binary_search.ipynb` は追跡しないまま残している（教員の判断待ち） |
| 難易度 | 親 README の A1 の行は変更していない（変更案は報告のみ） |

検証の結果は、最終報告と `scripts/run_reference_check.py` の出力を参照。

## 検証（2026-11-30、WSL2・Python 3.12.3。Windows ネイティブ Python 3.12.4 は unittest のみ）

| 検証 | 結果 |
| --- | --- |
| unittest（46 テストメソッド） | 未実装：成功（スキップ 1,168 件。subTest ごとに数える）／必須 6 だけ：成功（選択の 5 テストがスキップ）／参照実装：スキップなしで成功 |
| Notebook（Run All） | 未実装：[未実装] 44・[スキップ] 4・例外 0／必須だけ：[OK] 29・選択の [未実装] 15／参照実装：[OK] 44（約 5〜14 秒） |
| 親フォルダから・matplotlib なし | どちらも [OK] 44・例外 0（matplotlib なしでは図の代わりに文字で表示） |
| 誤りの例 23 種 | unittest・Notebook の両方で全件検出（無限ループは時間切れで検出） |
| 配布 ZIP | 23 ファイル、SHA-256 `ba0b062219fa08f41ec067f8df3ae4256b2cb5f531764326e0e361aedfe2d7f1`。リポジトリの外に展開し、未実装・必須だけ・全部の 3 状態で確認（Windows ネイティブ Python 3.12.4 の unittest も 3 状態で成功） |
