"""C-2：Level 1（グラフの表現・BFS・DFS・連結成分・除去）のテスト

Notebook の学生実装課題の関数をテストする（Notebook を保存してから実行）。
実行（c2-network-resilience ディレクトリで）:  python -m unittest tests.test_search -v
期待値は手計算、または関数とは別の方法（格子のマンハッタン距離など）で求めた値。
"""

import copy
import json
import unittest
from pathlib import Path

import netdata
from tests.notebook_tasks import student

SQUARE = {"A": ["B", "C"], "B": ["A", "D"], "C": ["A", "D"], "D": ["B", "C"]}
ISLANDS = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "D": ["E"], "E": ["D", "F"], "F": ["E"], "G": []}
BRIDGE = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B", "D"], "D": ["C", "E"], "E": ["D", "F", "G"],
          "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]}


EXPECTED = json.loads((Path(__file__).resolve().parent / "data" / "expected_graphs.json").read_text(encoding="utf-8"))


def expected_graph(name):
    """テスト用：NetworkX で作っておいた隣接リスト（tests/data/expected_graphs.json）を返す（学生の関数は使わない）"""
    return {node: list(adj) for node, adj in EXPECTED["graphs"][name]}


class TestBuildAdjacencyList(unittest.TestCase):

    def test_examples(self):
        self.assertEqual(student.build_adjacency_list(*netdata.mini_graph("square")), SQUARE)
        self.assertEqual(student.build_adjacency_list(*netdata.mini_graph("islands")), ISLANDS)
        self.assertEqual(student.build_adjacency_list(*netdata.mini_graph("bridge")), BRIDGE)

    def test_symmetric_and_sorted(self):
        nodes, edges = netdata.load_network("ba_30")
        graph = student.build_adjacency_list(nodes, edges)
        self.assertEqual(graph, expected_graph("tiny/ba_30"))
        self.assertEqual(list(graph), nodes)
        for u, adj in graph.items():
            self.assertEqual(adj, sorted(adj))
            for v in adj:
                self.assertIn(u, graph[v])
        self.assertEqual(sum(len(a) for a in graph.values()), 2 * len(edges))

    def test_duplicates_self_loops_isolated(self):
        self.assertEqual(student.build_adjacency_list([1, 2, 3], [(1, 2), (2, 1), (1, 2), (3, 3)]),
                         {1: [2], 2: [1], 3: []})
        nodes, edges = netdata.load_network("islands_12")
        graph = student.build_adjacency_list(nodes, edges)
        self.assertEqual(len(graph), 12)
        self.assertEqual([v for v in graph if not graph[v]], [9, 10, 11])

    def test_all_datasets_match_networkx(self):
        for size in ("tiny", "small"):
            for name in netdata.list_networks(size):
                with self.subTest(network=f"{size}/{name}"):
                    self.assertEqual(student.build_adjacency_list(*netdata.load_network(name, size)),
                                     expected_graph(f"{size}/{name}"))

    def test_empty_and_invalid(self):
        self.assertEqual(student.build_adjacency_list([], []), {})
        self.assertEqual(student.build_adjacency_list(["X"], []), {"X": []})
        with self.assertRaises(ValueError):
            student.build_adjacency_list(["A"], [("A", "Z")])

    def test_inputs_not_changed(self):
        nodes, edges = netdata.mini_graph("bridge")
        n0, e0 = list(nodes), list(edges)
        student.build_adjacency_list(nodes, edges)
        self.assertEqual((nodes, edges), (n0, e0))


class TestDegrees(unittest.TestCase):

    def test_degree_table(self):
        self.assertEqual(student.degree_table(BRIDGE), {"A": 2, "B": 2, "C": 3, "D": 2, "E": 3, "F": 2, "G": 3, "H": 1})
        self.assertEqual(student.degree_table({}), {})

    def test_highest(self):
        self.assertEqual(student.highest_degree_nodes(BRIDGE), ["C", "E", "G"])
        self.assertEqual(student.highest_degree_nodes(expected_graph("star_10")), [0])
        self.assertEqual(student.highest_degree_nodes({}), [])
        self.assertEqual(student.highest_degree_nodes({1: [], 0: []}), [0, 1])


class TestBFS(unittest.TestCase):

    def test_order(self):
        self.assertEqual(student.bfs_order(SQUARE, "A"), ["A", "B", "C", "D"])
        grid = expected_graph("grid_3x3")
        self.assertEqual(student.bfs_order(grid, 0), [0, 1, 3, 2, 4, 6, 5, 7, 8])

    def test_fifo_order_on_larger_grid(self):
        """BFS は近い順：訪問順に並べたマンハッタン距離が減らない"""
        grid = expected_graph("grid_6x7")
        order = student.bfs_order(grid, 0)
        dist = [v // 7 + v % 7 for v in order]
        self.assertEqual(dist, sorted(dist))
        self.assertEqual(len(order), 42)

    def test_distances(self):
        grid = expected_graph("grid_5x6")
        self.assertEqual(student.bfs_distances(grid, 0), {v: v // 6 + v % 6 for v in student.bfs_order(grid, 0)})
        cycle = expected_graph("cycle_10")
        self.assertEqual(student.bfs_distances(cycle, 0), {v: min(v, 10 - v) for v in [0, 1, 9, 2, 8, 3, 7, 4, 6, 5]})
        self.assertEqual(list(student.bfs_distances(cycle, 0)), [0, 1, 9, 2, 8, 3, 7, 4, 6, 5])

    def test_disconnected_isolated_cycles(self):
        self.assertEqual(student.bfs_order(ISLANDS, "D"), ["D", "E", "F"])
        self.assertEqual(student.bfs_order(ISLANDS, "G"), ["G"])
        self.assertEqual(student.bfs_distances(ISLANDS, "G"), {"G": 0})
        complete = expected_graph("complete_8")
        self.assertEqual(student.bfs_order(complete, 3), [3, 0, 1, 2, 4, 5, 6, 7])

    def test_invalid_and_unchanged(self):
        graph = copy.deepcopy(BRIDGE)
        student.bfs_order(graph, "A")
        student.bfs_distances(graph, "A")
        self.assertEqual(graph, BRIDGE)
        for func in (student.bfs_order, student.bfs_distances):
            with self.assertRaises(ValueError):
                func(SQUARE, "Z")


class TestDFS(unittest.TestCase):

    def test_order(self):
        self.assertEqual(student.dfs_order(SQUARE, "A"), ["A", "B", "D", "C"])
        grid = expected_graph("grid_3x3")
        self.assertEqual(student.dfs_order(grid, 0), [0, 1, 2, 5, 4, 3, 6, 7, 8])
        self.assertEqual(student.dfs_order(ISLANDS, "E"), ["E", "D", "F"])

    def test_goes_deep(self):
        """DFS は 1 つの経路を深く進む：リング型では隣をたどって一周する"""
        cycle = expected_graph("cycle_10")
        self.assertEqual(student.dfs_order(cycle, 0), list(range(10)))

    def test_same_reachable_set_as_bfs(self):
        for name in netdata.list_networks("tiny"):
            graph = expected_graph(f"tiny/{name}")
            for start in list(graph)[:3]:
                with self.subTest(network=name, start=start):
                    order = student.dfs_order(graph, start)
                    self.assertEqual(len(order), len(set(order)))
                    self.assertEqual(set(order), set(student.bfs_order(graph, start)))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            student.dfs_order(SQUARE, "Z")


class TestComponents(unittest.TestCase):

    def test_examples(self):
        self.assertEqual(student.connected_components(ISLANDS), [["A", "B", "C"], ["D", "E", "F"], ["G"]])
        self.assertEqual(student.connected_components(SQUARE), [["A", "B", "C", "D"]])
        self.assertEqual(student.connected_components({3: [], 1: [], 2: []}), [[3], [1], [2]])
        self.assertEqual(student.connected_components({}), [])

    def test_islands_12(self):
        graph = expected_graph("tiny/islands_12")
        self.assertEqual(student.connected_components(graph), [[0, 1, 2], [3, 4, 5, 6], [7, 8], [9], [10], [11]])
        self.assertEqual(student.largest_component_size(graph), 4)

    def test_largest(self):
        self.assertEqual(student.largest_component_size(ISLANDS), 3)
        self.assertEqual(student.largest_component_size({1: [2], 2: [1], 3: [4], 4: [3]}), 2)
        self.assertEqual(student.largest_component_size({}), 0)
        self.assertEqual(student.largest_component_size(expected_graph("tiny/grid_4x5")), 20)

    def test_components_match_networkx(self):
        for name, comps in EXPECTED["components"].items():
            with self.subTest(network=name):
                self.assertEqual(sorted(student.connected_components(expected_graph(name))), comps)

    def test_partition(self):
        """すべてのノードがちょうど 1 つの成分に入る"""
        for name in netdata.list_networks("tiny"):
            graph = expected_graph(f"tiny/{name}")
            with self.subTest(network=name):
                comps = student.connected_components(graph)
                flat = [v for c in comps for v in c]
                self.assertEqual(sorted(flat), sorted(graph))


class TestRemove(unittest.TestCase):

    def test_remove_nodes(self):
        after = student.remove_nodes(BRIDGE, ["D"])
        self.assertEqual(after, {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "E": ["F", "G"],
                                 "F": ["E", "G"], "G": ["E", "F", "H"], "H": ["G"]})
        self.assertEqual(student.remove_nodes(SQUARE, ["A", "B", "C", "D"]), {})
        star = expected_graph("star_6")
        self.assertEqual(student.remove_nodes(star, [0]), {1: [], 2: [], 3: [], 4: [], 5: []})

    def test_remove_nodes_no_dangling_neighbors(self):
        graph = expected_graph("tiny/ba_30")
        after = student.remove_nodes(graph, [0, 1, 2])
        for u, adj in after.items():
            for v in adj:
                self.assertIn(v, after)

    def test_remove_edges(self):
        after = student.remove_edges(BRIDGE, [("D", "C"), ("G", "H")])
        self.assertEqual(after["C"], ["A", "B"])
        self.assertEqual(after["D"], ["E"])
        self.assertEqual(after["H"], [])
        self.assertEqual(len(after), 8)

    def test_original_unchanged_and_new_object(self):
        graph = copy.deepcopy(BRIDGE)
        a = student.remove_nodes(graph, ["C"])
        b = student.remove_edges(graph, [("A", "B")])
        c = student.remove_nodes(graph, [])
        self.assertEqual(graph, BRIDGE)
        self.assertEqual(c, BRIDGE)
        self.assertIsNot(c, graph)
        a["A"].append("X")
        b["A"].append("X")
        c["A"].append("X")
        self.assertEqual(graph, BRIDGE)

    def test_invalid(self):
        for args in [(SQUARE, ["Z"]), (SQUARE, ["A", "A"])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.remove_nodes(*args)
        for args in [(SQUARE, [("A", "D")]), (SQUARE, [("A", "B"), ("B", "A")]), (SQUARE, [("Z", "A")])]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.remove_edges(*args)


if __name__ == "__main__":
    unittest.main()
