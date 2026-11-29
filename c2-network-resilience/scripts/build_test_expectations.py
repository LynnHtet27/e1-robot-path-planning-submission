"""【教員用】テストの期待値（隣接リスト）を、NetworkX で作る

学生の関数・教員の参照実装とは別の実装（NetworkX）で、tests/data/expected_graphs.json を作る（独立した期待値）。
公開テストに隣接リストを作るコード（L1-1 の解答に相当）を書かないため、期待値はデータとして持つ。
NetworkX は教員の検証用（学生には不要）。

使い方（c2-network-resilience ディレクトリで）:
    <networkx がある python> scripts/build_test_expectations.py
"""

import json
import sys
from pathlib import Path

import networkx as nx

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

import netdata  # noqa: E402

OUTPUT = PROJECT_DIR / "tests" / "data" / "expected_graphs.json"

GENERATED = {
    "star_5": netdata.star_graph(5), "star_6": netdata.star_graph(6), "star_10": netdata.star_graph(10),
    "grid_3x3": netdata.grid_graph(3, 3), "grid_5x6": netdata.grid_graph(5, 6), "grid_6x7": netdata.grid_graph(6, 7),
    "cycle_10": netdata.cycle_graph(10), "complete_8": netdata.complete_graph(8), "path_50": netdata.path_graph(50),
}


def adjacency_by_networkx(nodes, edges):
    G = nx.Graph()
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)
    G.remove_edges_from(nx.selfloop_edges(G))
    return [[v, sorted(G.neighbors(v))] for v in nodes]        # キーの順をそのまま残すため、[ノード, 隣接] の組で保存


def main():
    graphs = dict(GENERATED)
    for name in netdata.list_networks("tiny"):
        graphs[f"tiny/{name}"] = netdata.load_network(name)
    for name in netdata.list_networks("small"):
        graphs[f"small/{name}"] = netdata.load_network(name, "small")
    data = {"note": "NetworkX " + nx.__version__ + " で作った隣接リスト（[ノード, 隣接ノードの小さい順]）。scripts/build_test_expectations.py",
            "graphs": {name: adjacency_by_networkx(*g) for name, g in graphs.items()},
            "components": {name: sorted(sorted(c) for c in nx.connected_components(_graph(*g)))
                           for name, g in graphs.items()}}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"作成: {OUTPUT}（{len(graphs)} グラフ、{OUTPUT.stat().st_size:,} バイト）")


def _graph(nodes, edges):
    G = nx.Graph()
    G.add_nodes_from(nodes)
    G.add_edges_from(edges)
    return G


if __name__ == "__main__":
    main()
