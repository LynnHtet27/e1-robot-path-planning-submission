# C-2 設計メモ（教員用）

## 1. 隣接リストの約束

`dict`：ノード → 隣接ノードの `list`（小さい順）。キーの順は入力のノード一覧の順。無向（両方向に登録）、重複エッジは 1 本、自己ループは登録しない、
孤立ノードは `[]` で残す、ノード一覧にない端・ないノード／エッジの除去・同じものの 2 回指定は `ValueError`、空は `{}`、関数は引数を変更しない。
隣接ノードを list にするのは探索順を再現可能にするため（set の反復順に依存しない）。

## 2. 学生実装課題（19 関数）

| ID | 関数 | 仕様の要点 |
| --- | --- | --- |
| L1-1 | `build_adjacency_list(nodes, edges)` | 上の約束 |
| L1-2a/b | `degree_table`・`highest_degree_nodes` | 最大次数のノードを小さい順。空は [] |
| L1-3a/b | `bfs_order`・`bfs_distances` | deque、キューに入れるときに visited、隣接リストの順。ないノードは ValueError |
| L1-4 | `dfs_order` | list のスタック、取り出したときに visited を確かめる、隣接ノードを逆順に積む（小さい順に深く進む） |
| L1-5 | `connected_components` | 各成分は小さい順、成分は graph のキーの順に初出の順 |
| L1-6 | `largest_component_size` | 空は 0 |
| L1-7a/b | `remove_nodes`・`remove_edges` | 新しい dict（元を変えない）、キーの順を保つ |
| L2-1 | `random_failure_order(items, seed)` | `sorted(items)` を `random.Random(seed).shuffle`。重複なし・再現可能 |
| L2-2a | `degree_attack_order` | 障害前の次数の降順、同じなら小さいノード |
| L2-2b（選択） | `adaptive_degree_attack_order` | 除くたびに次数を計算し直す |
| L2-3a | `resilience_metrics(graph, n0)` | nodes・edges・components・largest・s_initial（÷n0）・s_remaining（÷残り）・isolated・average_degree。分母 0 → 0.0 |
| L2-3b | `node_failure_curve(graph, order, counts)` | 同じ系列の先頭 k 個を除く。removal_rate = k ÷ n0 |
| L2-4 | `graph_summary` | density = 2m ÷ (n(n−1))、n < 2 は 0.0 |
| L2-5a/b | `edge_list`・`edge_failure_curve` | (u, v) で u < v。removal_rate = k ÷ 障害前のエッジ数、S は ÷ n0 |
| L3-1（選択） | `restore_nodes(original, current, nodes)` | 戻したノードと、両端が存在する original のエッジだけを戻す。current で除かれていたエッジは戻さない |

## 3. 設計上の判断

- **Notebook 中心**：学生の TODO はすべて Notebook。`tests/notebook_tasks.py` が保存された Notebook の学生実装課題のセルだけを実行して関数を取り出すので、unittest でも同じ関数をテストできる。
- **公開テストに解答を書かない**：期待値の隣接リスト・連結成分は NetworkX で作ったデータ（`tests/data/expected_graphs.json`）、BFS の距離は格子のマンハッタン距離・リングの min(i, n−i) など、別の方法で求めた。
  作成中、テストの補助関数が L1-1 の解答そのものになっていたことに気づき、データに置き換えた。
- **教員提供の生成関数は (nodes, edges) を返す**：隣接リストを作る処理（L1-1）を先に提供しないため。Level 0 は手書きの dict とエッジ一覧で説明する。
- **障害系列**：除去率ごとに別に選ばず、1 つの順番の先頭 k 個を除く（段階的な除去）。ランダム障害は 10 試行（seed 0〜9）。ネットワークを作る seed とは別。
- **次数の同点**：ノードの小さい順。障害前の次数で固定（L2-2a）を基本、計算し直す方法（L2-2b）は選択。
- **比較の公平性**：Small は 400 ノード・760〜800 エッジにそろえた。er_400 は初めから非連結（最大 391）なので、表に `largest@0%` を出す。
- **計算資源**：Run All は数秒。図は 300 ノードまで（`netviz.MAX_DRAW_NODES`）、Benchmark は 20,000 ノードまで（`netbench.MAX_BENCH_NODES`）、既定は 3,600 まで。
- **可視化**：座標は 1 回作って使い回す（障害前後で同じ座標）。グループは色＋形＋凡例（ノード数）、除去したノードは × 印、除去したエッジは点線。日本語フォントがなければラベルを英語に（`netviz.label`）。matplotlib がなければ文字で表示。
- **誤りの例 16 種類**（`solutions/student_mistakes.py`）：「visited を更新しない」は実際には終わらないので、検証用に 20 万ステップで例外を出す形にした。
  「エッジ除去率をノード数で割る」は、ノード数＝エッジ数のグラフ（square・cycle）では見つからなかったため、bridge（ノード 8・エッジ 9）の確認を追加した。
