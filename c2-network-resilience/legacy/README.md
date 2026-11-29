# legacy/：改訂前の C2 教材（使いません）

2026 年 11 月の改訂前の C2 教材です。**新しい教材（`../C2_network_resilience_starter.ipynb`）では使いません。** 学生配布用の ZIP にも含めません。

| ファイル | 内容 |
| --- | --- |
| `README_legacy.md` | 改訂前の README（RQ1〜RQ3、Core 1〜9、Advanced A〜E、教科書コードの準備の手順） |
| `network.py` | スター・リング・メッシュ・ランダム型の生成、次数（完成したコード） |
| `traversal.py` | DFS・BFS（**教科書の `FixedStack`・`FixedQueue` を import**。完成したコード） |
| `resilience.py` | ノード・リンクの除去、連結成分、最大連結成分（**教科書の `FixedQueue` を import**。完成したコード） |
| `benchmark.py`・`starter.py` | 実行例 |
| `tests/` | 改訂前のテスト |

- `traversal.py`・`resilience.py` は教科書のサンプルコード（Git で追跡していない）がないと動きません。
- これらのコードは、新しい教材の Level 1 の課題（BFS・DFS・連結成分・除去など）の完成版に近い内容で、初回コミット（`7e2966d`）から公開されています。
- 削除せずに残しているのは、改訂の経緯を確認できるようにするためです。不要になったら教員が削除を判断します。
