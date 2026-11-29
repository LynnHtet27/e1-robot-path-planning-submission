# C-2 設計メモ（教員用）

## 1. 隣接リストの約束

`dict`：ノード → 隣接ノードの `list`（小さい順）。キーの順は入力のノード一覧の順。無向（両方向に登録）、重複エッジは 1 本、自己ループは登録しない、
孤立ノードは `[]` で残す、ノード一覧にない端・ないノード／エッジの除去・同じものの 2 回指定は `ValueError`、空は `{}`、関数は引数を変更しない。
隣接ノードを list にするのは探索順を再現可能にするため（set の反復順に依存しない）。

## 2. 学生実装課題（19 関数。必須 14・選択 5）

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
| L2-4（選択） | `graph_summary` | density = 2m ÷ (n(n−1))、n < 2 は 0.0 |
| L2-5a/b（選択） | `edge_list`・`edge_failure_curve` | (u, v) で u < v。removal_rate = k ÷ 障害前のエッジ数、S は ÷ n0 |
| L3-1（選択） | `restore_nodes(original, current, nodes)` | 戻したノードと、両端が存在する original のエッジだけを戻す。current で除かれていたエッジは戻さない |

## 3. 必須と選択（2026-11-30 の見直し）

| 関数 | 章 | 学修目的 | 依存する関数 | 難易度 | 見直し前 | 見直し後 | 理由 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| build_adjacency_list | 3 | dict・list・set、無向グラフ | なし | ★★ | 必須 | 必須 | Level 1 は維持 |
| degree_table | 3 | 次数 | なし | ★ | 必須 | 必須 | 同上 |
| highest_degree_nodes | 3 | 最大値の探索 | degree_table | ★ | 必須 | 必須 | 同上 |
| bfs_order | 4 | キュー（FIFO）・visited | なし | ★★ | 必須 | 必須 | 同上 |
| bfs_distances | 4 | 最短ホップ数 | なし | ★★ | 必須 | 必須 | 同上 |
| dfs_order | 4 | スタック（LIFO） | なし | ★★ | 必須 | 必須 | 同上 |
| connected_components | 4 | BFS のくり返し | bfs_order（dfs_order でも可） | ★★ | 必須 | 必須 | 同上 |
| largest_component_size | 4 | 最大連結成分 | connected_components | ★ | 必須 | 必須 | 同上 |
| remove_nodes | 5 | 元を変えない除去 | なし | ★★ | 必須 | 必須 | 同上 |
| remove_edges | 5 | 元を変えない除去 | なし | ★★ | 必須 | 必須 | 同上 |
| random_failure_order | 5 | seed・再現性 | なし | ★ | 必須 | **必須** | ランダム障害の評価に必要 |
| degree_attack_order | 5 | ソートのキー | degree_table | ★ | 必須 | **必須** | 高次数ノードの障害の評価に必要 |
| resilience_metrics | 5 | S_initial・S_remaining | connected_components・largest_component_size | ★★ | 必須 | **必須** | 指標の算出に必要 |
| node_failure_curve | 5 | 障害系列・曲線 | remove_nodes・resilience_metrics | ★★ | 必須 | **必須** | 構造の比較（第6章）・曲線に必要 |
| graph_summary | 6 | 密度 | connected_components ほか | ★ | 必須 | 選択 | 比較表は教員提供コード（`netdata.edge_stats`・曲線の 0 個の行）で出せる |
| edge_list | 5 | エッジの列挙 | なし | ★ | 必須 | 選択 | エッジ障害の詳細分析は選択 |
| edge_failure_curve | 5 | エッジ除去率の分母 | remove_edges・edge_list・resilience_metrics | ★★ | 必須 | 選択 | 同上 |
| adaptive_degree_attack_order | 5 | 適応的順位方式 | remove_nodes・degree_table | ★★ | 選択 | 選択 | 独自開発の候補 |
| restore_nodes | 7 | 回復 | なし | ★★★ | 選択 | 選択 | Level 3 |

必須の 14 関数は、選択の関数に依存しない（`scripts/run_reference_check.py` の 2b：必須だけ実装した Notebook を Run All して、例外 0・必須の確認がすべて [OK]・[未実装] は選択だけで確認）。
必須の数が 4 になったのは、ランダム障害・高次数ノードの障害・指標・構造の比較に、この 4 関数がすべて必要で、これ以上減らせないため。

## 4. 設計上の判断

- **Notebook 中心**：学生の TODO はすべて Notebook。`tests/notebook_tasks.py` が保存された Notebook の学生実装課題のセルだけを実行して関数を取り出すので、unittest でも同じ関数をテストできる。
- **公開テストに解答を書かない**：期待値の隣接リスト・連結成分は NetworkX で作ったデータ（`tests/data/expected_graphs.json`）、BFS の距離は格子のマンハッタン距離・リングの min(i, n−i) など、別の方法で求めた。
  作成中、テストの補助関数が L1-1 の解答そのものになっていたことに気づき、データに置き換えた。
- **教員提供の生成関数は (nodes, edges) を返す**：隣接リストを作る処理（L1-1）を先に提供しないため。Level 0 は手書きの dict とエッジ一覧で説明する。
- **障害系列**：除去率ごとに別に選ばず、1 つの順番の先頭 k 個を除く（段階的な除去）。ランダム障害は 10 試行（seed 0〜9）。ネットワークを作る seed とは別。
- **次数の同点**：ノードの小さい順。障害前の次数で固定（L2-2a）を基本、計算し直す方法（L2-2b）は選択。
- **比較の公平性**：Small は 400 ノード・760〜800 エッジにそろえた（完全には同じでない）。第6章で、エッジ数・平均次数・最大次数・孤立ノード数・障害前の最大連結成分を表にする（`netdata.edge_stats`）。er_400 は初めから非連結（最大 391）。
- **ばらつき**：ランダム障害は除去率 10・20・40・60% の平均・標準偏差（標本、n−1）・最小・最大を表にする（教員提供コード。学生の必須課題は増やしていない）。
- **Benchmark**：list と set は同じ中身・同じ検索値（n÷50 回）、キューは同じ n 個を全部取り出す時間（生成は `timed_with_setup` で除外）。BFS と DFS はどちらも O(V+E) で、時間差は実装の定数の違い。
- **計算資源**：Run All は数秒。図は 300 ノードまで（`netviz.MAX_DRAW_NODES`）、Benchmark は 20,000 ノードまで（`netbench.MAX_BENCH_NODES`）、既定は 3,600 まで。
- **可視化**：座標は 1 回作って使い回す（障害前後で同じ座標）。グループは色＋形＋凡例（ノード数）、除去したノードは × 印、除去したエッジは点線。日本語フォントがなければラベルを英語に（`netviz.label`）。matplotlib がなければ文字で表示。
- **誤りの例 16 種類**（`solutions/student_mistakes.py`）：「visited を更新しない」は実際には終わらないので、検証用に 20 万ステップで例外を出す形にした。
  「エッジ除去率をノード数で割る」は、ノード数＝エッジ数のグラフ（square・cycle）では見つからなかったため、bridge（ノード 8・エッジ 9）の確認を追加した。
