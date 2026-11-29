"""【教員用】Tiny・Small の合成ネットワークを data/ に作る

すべて netdata.py の生成関数と固定の seed から作る合成データ（実在のネットワークではない）。
同じ Python で何度実行しても同じファイルになる。作り直したら data/data_dictionary.md の数を確かめること。

使い方（c2-network-resilience ディレクトリで）:
    python3 scripts/generate_datasets.py
"""

import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

import netdata  # noqa: E402

TINY = {
    "path_10": netdata.path_graph(10),
    "cycle_10": netdata.cycle_graph(10),
    "star_10": netdata.star_graph(10),
    "grid_4x5": netdata.grid_graph(4, 5),
    "complete_8": netdata.complete_graph(8),
    "er_30": netdata.random_gnm(30, 45, seed=101),
    "ws_30": netdata.watts_strogatz(30, 4, 0.2, seed=102),
    "ba_30": netdata.barabasi_albert(30, 2, seed=103),
}

# 400 ノード。エッジ数をほぼそろえる（格子 760、ほかは 796〜800）
SMALL = {
    "grid_20x20": netdata.grid_graph(20, 20),
    "er_400": netdata.random_gnm(400, 800, seed=201),
    "ws_400": netdata.watts_strogatz(400, 4, 0.1, seed=202),
    "ba_400": netdata.barabasi_albert(400, 2, seed=203),
}


def main():
    for size, networks in (("tiny", TINY), ("small", SMALL)):
        for name, (nodes, edges) in networks.items():
            netdata.save_network(nodes, edges, netdata.DATA_DIR / size, name)
            print(f"{size}/{name}: {netdata.describe(nodes, edges)}")
    # 非連結で孤立ノードを含む Tiny（ノード一覧がないと孤立ノードが失われる例）
    nodes = list(range(12))
    edges = sorted([(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (5, 6), (3, 6), (7, 8)])
    netdata.save_network(nodes, edges, netdata.DATA_DIR / "tiny", "islands_12")
    print(f"tiny/islands_12: {netdata.describe(nodes, edges)}")


if __name__ == "__main__":
    main()
