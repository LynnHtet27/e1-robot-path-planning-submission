# C-2 既存教材の監査と移行（Phase 0）

監査日：2026-11-30　対象：`c2-network-resilience/`（main `1e4b62a` 時点。C-2 の最終変更は初回コミット `7e2966d`）

## 1. 既存教材の概要

| 項目 | 内容 |
| --- | --- |
| 正式な課題名 | C2：サイバー攻撃・障害に強いネットワーク構造の設計（ディレクトリ名・課題名とも維持。英語の副題 Network Resilience を追加） |
| 既存 RQ | RQ1 ネットワーク構造と接続性／RQ2 障害・攻撃への耐性／RQ3 DFS・BFS の活用 |
| 課題 | Core 1〜9（4 種類の生成、DFS・BFS、単一障害、連結性、最大連結成分、構造の比較、規模の変更、表・グラフ、O(V+E)）、Advanced A〜E（ランダム／標的型、WS・BA、効率と代替経路、関節点・橋、コスト制約） |
| 形式 | `.py` 5 本（`starter.py` 実行例、`network.py`、`traversal.py`、`resilience.py`、`benchmark.py`）＋ テスト 3 本。Notebook なし |
| 完成・未実装 | 生成・DFS・BFS・連結成分・除去・指標は**すべて完成**。TODO はコメント（再帰 DFS、最短経路、ランダム／標的型障害、効率、関節点・橋、実験） |
| データ | ファイルなし（コードで生成。ランダム型は seed 指定） |
| 外部ライブラリ | なし（教科書のコードを除く）。Advanced で NetworkX・Matplotlib を任意 |
| チーム人数 | 既存資料に記載なし → 3〜4 名を想定 |
| 学修段階との適合 | 探索・連結成分が完成済みで、学生がキュー・スタック・visited を実装する機会がない。教科書コードの配置が必要で、clone 直後は動かない |

## 2. 教科書サンプルコードへの依存

| ファイル | 該当箇所 | 依存している機能 | 教科書コードがないと | 代替方法（改訂後） |
| --- | --- | --- | --- | --- |
| `traversal.py` | `from textbook.fixed_queue import FixedQueue`、`from textbook.fixed_stack import FixedStack` | DFS のスタック、BFS のキュー | `import traversal` が失敗 → `starter.py`・`benchmark.py`・`tests/test_traversal.py` が動かない | 学生が Notebook で `list`（スタック）と `collections.deque`（キュー）を使って実装（C2-L1-3・L1-4） |
| `resilience.py` | `from textbook.fixed_queue import FixedQueue`（`connected_components`） | 連結成分の BFS | `import resilience` が失敗 → `tests/test_resilience.py` ほか | 学生が実装（C2-L1-5） |
| `textbook/__init__.py` | 空ファイル | import のため | — | 追跡を外した（`git rm`） |
| `README.md` | 8 章「教科書との関連」・末尾「教科書サンプルコードの準備」 | ダウンロードと配置の指示 | — | 新 README から削除。教科書は「参考文献（任意）」 |

- 教科書の `fixed_queue.py`・`fixed_stack.py` は、ルートの `.gitignore`（`**/textbook/**/*.py`）で除外され、**Git の履歴に含まれたことはない**（追跡されていたのは空の `__init__.py` だけ）。
  教員のローカルの `textbook/fixed_queue.py`・`fixed_stack.py`（Git 管理外）は、安全を確認して 2026-11-30 に削除した（`docs/teacher_guide.md` 2 章）。

## 3. 旧 .py ファイルの分類と移行先

| 旧ファイル | 分類 | 移行先 |
| --- | --- | --- |
| `network.py` の `star`・`ring`・`mesh`・`random_graph` | 教員提供の補助モジュールとして書き直し | `netdata.py`（`star_graph`・`cycle_graph`・`grid_graph`・`random_gnp` ほか。隣接リストではなく (nodes, edges) を返す） |
| `network.py` の `degrees`・`count_edges`・`format_graph` | Notebook の学生実装課題 | `degree_table`（L1-2）、`edge_list`（L2-5）など |
| `traversal.py` の `dfs`・`bfs` | **教科書依存のため代替実装が必要** ＋ Notebook の学生実装課題 | `dfs_order`（L1-4）、`bfs_order`・`bfs_distances`（L1-3） |
| `resilience.py` の `remove_node`・`remove_edge`・`connected_components`・`largest_component_size`・`largest_component_ratio` | 同上（`connected_components` は教科書依存） | `remove_nodes`・`remove_edges`（L1-7）、`connected_components`（L1-5）、`largest_component_size`（L1-6）、`resilience_metrics`（L2-3a、S_initial・S_remaining） |
| `starter.py`（4 構造・単一障害の比較） | Notebook の説明・実行例 | 第2章（Level 0）、第6章（Tiny の比較） |
| `benchmark.py`（1 回の測定例と TODO） | Notebook の説明・実験 | 第8章、`netbench.py` |
| `tests/test_network.py` ほか 3 本 | 旧教材 | 削除（新しいテストは `tests/`） |
| 旧 README | 旧教材 | 削除（内容は新 README・Notebook・TASKS に統合） |

旧ファイルは、いったん `git mv` で `legacy/` に移し（`67f0246`）、教員の判断で 2026-11-30 に現在のツリーから削除した。初回コミット `7e2966d` と `67f0246` から復元できる（`docs/teacher_guide.md` 2 章）。

## 4. 公開済みの完成コード（既知の問題）

初回コミット `7e2966d`（公開済み）と、このブランチの `67f0246`（`legacy/` に移した状態）の `traversal.py`・`resilience.py`・`network.py` に、新しい Level 1 の
`bfs_order`・`bfs_distances`・`dfs_order`・`connected_components`・`largest_component_size`・`remove_nodes`・`remove_edges`・`degree_table`
に相当する完成コードがある（教科書の固定長スタック・キューを使う版。関数名・引数・戻り値の形は新しい課題と異なる）。
履歴は書き換えていない。新しいコミットに完成解答は含めていない。評価では、理解・説明・テスト・実験・独自開発を重視することを推奨する（教員判断）。

## 5. 既存 RQ と改訂後 RQ の対応

| 改訂前 | 改訂後 |
| --- | --- |
| RQ1 構造と接続性（次数・到達可能性・連結成分・代替経路・密度） | RQ1（表現・次数）、RQ2（接続性）、RQ4（構造と耐障害性） |
| RQ2 障害・攻撃への耐性（ランダム・中心ノード・高次数・単一障害点） | RQ3（障害による機能低下）、RQ4、Level 3（関節点・橋） |
| RQ3 DFS・BFS の活用（到達可能性・連結成分・最短ホップ数・計算量） | RQ2、第8章（Benchmark） |
| Advanced A〜E | Level 2（A：ランダム・標的型）、第6章（B：WS・BA）、Level 3（C：効率、D：関節点・橋、E：コスト） |
| （なし） | RQ5（回復と改善） |
