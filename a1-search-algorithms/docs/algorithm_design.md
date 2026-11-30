# A-1 設計メモ（関数一覧・仕様・設計上の判断）

## 学生実装課題（Notebook 内、11 関数。必須 6）

| ID | 関数 | 必須 | 仕様の要点 |
| --- | --- | --- | --- |
| A1-L1-1 | `seq_search_count(a, key)` | ○ | (最初の一致位置 または -1, 探索回数)。空は (-1, 0) |
| A1-L1-2 | `bin_search_count(a, key)` | ○ | 昇順の a。`pc = (pl + pr) // 2`。中央を 1 個調べるたびに 1 回。空は (-1, 0)。重複はどの一致位置でもよい |
| A1-L1-3 | `binary_worst_count(n)` | ○ | n ≥ 1 は ⌊log₂n⌋ + 1、n = 0 は 0。負・非整数は ValueError |
| A1-L2-1 | `search_stats(search_count, a, keys)` | ○ | queries・found・success_rate・total_count・mean_count・max_count。空の keys は率・平均 0.0 |
| A1-L2-2 | `strategy_total_times(q, t_sort, t_linear, t_binary)` | ○ | (Q·t_linear, t_sort + Q·t_binary)。不正な入力は ValueError |
| A1-L2-3 | `break_even_queries(t_sort, t_linear, t_binary)` | ○ | t_linear > t_binary なら Q* = t_sort/(t_linear − t_binary)、min_q = ⌊Q*⌋ + 1。そうでなければ両方 None |
| A1-L3-1 | `lower_bound(a, key)` | 選択 | bisect_left と同じ |
| A1-L3-2 | `upper_bound(a, key)` | 選択 | bisect_right と同じ |
| A1-L3-3 | `range_search(a, low, high)` | 選択 | low 以上 high 以下（O(log N + K)）。low > high は [] |
| A1-L3-4 | `interpolation_search_count(a, key)` | 選択 | 両端が同じ値でも 0 で割らない |
| A1-L3-5 | `jump_search_count(a, key)` | 選択 | √N ずつ飛んでから線形探索 |

## 設計上の判断

- **探索回数**＝調べたデータ要素の個数。比較演算子の回数・ループの回数・時間とは区別する。
- 線形探索の理論値：重複なし・成功する値を一様に選ぶとき平均 (N+1)/2、失敗は N。二分探索の最悪 ⌊log₂N⌋ + 1（N = 1000 なら 10、log₂N ≈ 9.97 ではない）。`math.log2` の浮動小数点誤差（例：2⁵⁰ − 1）を避けるため、整数の計算を勧める。
- 損益分岐点：Q·(t_linear − t_binary) > t_sort。厳密に有利になる最小の整数は ⌊Q*⌋ + 1（Q* が整数なら同点なので +1）。t_linear ≤ t_binary は有限の分岐点なし（0 で割らない・負を返さない）。
- 未整列データとソート後では添字の意味が違うので、結果の正しさは「添字の値が探索値と同じか」で判定する（`searchbench.check_results`）。
- 時間の測定：同じ探索要求 Q 回をまとめて測り 1 回あたりに換算。`timed` は repeat 回の中央値。`sorted()` で元データを変えない。
- 計算資源：N は既定で 10 万まで。`searchbench.MAX_LINEAR_WORK`（N × Q ≤ 2,000 万）を超える線形探索は limit を明示しないと実行しない。Run All は WSL2 で約 15 秒（参照実装）。
- 公開コード（教員提供モジュール・tests・Notebook）に探索アルゴリズムの完成コードを書かない。tests の期待値はリテラル・手で数えた値・性質（a[i] == key）・標準ライブラリ（bisect・list.index）。
- 選択課題に必須の実験が依存しない（第7章の比較は bisect と set を直接使う）。
