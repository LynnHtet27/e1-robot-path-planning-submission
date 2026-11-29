# data/：ネットワークのデータ

この教材のネットワークは、すべて**教材用に作った合成データ**です。実在する通信網・交通網・電力網の観測データではありません。
公開ネットワークデータ（SNAP など）は使っていません（再配布の条件を確かめる必要がなく、ダウンロードも不要です）。

| フォルダ | 段階 | 大きさ | 目的 |
| --- | --- | --- | --- |
| （Notebook の中） | Mini | 4〜8 ノード | 手で計算して確かめる。`netdata.MINI_GRAPHS`（square・islands・bridge） |
| `tiny/` | Tiny | 8〜30 ノード | 動作確認、典型的な構造の比較、境界条件（非連結・孤立ノード） |
| `small/` | Small | 400 ノード | 障害の曲線、複数回の試行、エッジ数をそろえた構造の比較 |
| （Notebook の中で作る） | Benchmark | 400〜3,600 ノード（上限 20,000） | 実行時間の測定（保存しない） |

各ネットワークは 2 つの CSV です。

- `<名前>_nodes.csv`：ノードの一覧（列 `node_id`）。**エッジのない孤立ノードも失われないように**、ノードの一覧を別に持っています。
- `<名前>_edges.csv`：エッジの一覧（列 `source,target`）。無向なので、`source` と `target` の順番に意味はありません。

読み込み：`nodes, edges = netdata.load_network("cycle_10")`、`netdata.load_network("er_400", "small")`。一覧：`netdata.list_networks("tiny")`。

項目・数・作り方の詳細は [data_dictionary.md](data_dictionary.md)、出典と利用条件は [dataset_sources.md](dataset_sources.md) を見てください。
