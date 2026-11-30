# A-1 データ辞書

## Tiny データ（data/tiny/*.json）

形式：`{"description": 説明, "values": 整数のリスト}`

| 名前 | 件数 | 並び | 重複 | 作り方（searchdata） | 主な用途 |
| --- | --- | --- | --- | --- | --- |
| `sorted_unique_20` | 20 | 昇順 | なし | `sorted_unique(20)` → 0, 2, ..., 38 | 二分探索の手計算・奇数で探索失敗 |
| `sorted_duplicates_30` | 30 | 昇順 | あり（0〜70 の 10 刻み 8 種類） | `sorted_with_duplicates(30, 8, seed=1)` | 重複時の返り値、lower/upper bound |
| `unsorted_unique_50` | 50 | 未整列 | なし | `shuffled_unique(50, seed=2)` | 線形探索、ソートしてからの二分探索 |
| `random_integers_100` | 100 | 未整列 | あり（-50〜50） | `random_integers(100, -50, 50, seed=3)` | 独自開発の試し用 |

## 生成するデータ（ファイルにしない）

| 関数 | 内容 |
| --- | --- |
| `sorted_unique(n)` | 0, 2, ..., 2(n−1)。昇順・重複なし。奇数は必ず探索失敗 |
| `shuffled_unique(n, seed)` | 上と同じ値を並べかえた未整列のリスト |
| `sorted_with_duplicates(n, distinct, seed)` | distinct 種類の値（0, 10, 20, ...）を n 個、昇順 |
| `random_integers(n, low, high, seed)` | low 以上 high 以下のランダムな整数 |
| `make_queries(a, q, kind, seed)` | 探索要求 q 個。kind：hit・miss・mixed・first・middle・last・skewed |

「データの値の分布」（例：一様に並んだ偶数）と「探索要求の分布」（例：skewed は先頭 10% の値を 80% の確率で選ぶ）は別のものです。
