"""C-2：Level 2（障害の順番・指標・曲線・要約・エッジ障害）のテスト

実行（c2-network-resilience ディレクトリで）:  python -m unittest tests.test_resilience -v
"""

import copy
import random
import unittest

import netdata
from tests.notebook_tasks import student
from tests.test_search import BRIDGE, ISLANDS, SQUARE, expected_graph

PATH5 = {0: [1], 1: [0, 2], 2: [1, 3], 3: [2, 4], 4: [3]}


def expected_shuffle(items, seed):
    order = sorted(items)
    random.Random(seed).shuffle(order)
    return order


class TestFailureOrders(unittest.TestCase):

    def test_random_order_spec(self):
        self.assertEqual(student.random_failure_order(["E", "C", "A", "D", "B"], 1), ["C", "D", "E", "A", "B"])
        items = list(range(40))
        random.Random(9).shuffle(items)
        for seed in (0, 1, 2026):
            with self.subTest(seed=seed):
                self.assertEqual(student.random_failure_order(items, seed), expected_shuffle(items, seed))

    def test_random_order_reproducible_no_duplicates_unchanged(self):
        items = [5, 3, 9, 1, 7]
        copy_items = list(items)
        a = student.random_failure_order(items, 4)
        self.assertEqual(a, student.random_failure_order(items, 4))
        self.assertEqual(sorted(a), sorted(items))
        self.assertEqual(items, copy_items)
        self.assertNotEqual(student.random_failure_order(list(range(30)), 1),
                            student.random_failure_order(list(range(30)), 2))
        edges = [(0, 1), (1, 2), (0, 2)]
        self.assertEqual(sorted(student.random_failure_order(edges, 3)), sorted(edges))

    def test_degree_attack_order(self):
        self.assertEqual(student.degree_attack_order(BRIDGE), ["C", "E", "G", "A", "B", "D", "F", "H"])
        self.assertEqual(student.degree_attack_order(PATH5), [1, 2, 3, 0, 4])
        star = expected_graph("star_5")
        self.assertEqual(student.degree_attack_order(star), [0, 1, 2, 3, 4])
        graph = copy.deepcopy(BRIDGE)
        student.degree_attack_order(graph)
        self.assertEqual(graph, BRIDGE)

    def test_adaptive_order(self):
        self.assertEqual(student.adaptive_degree_attack_order(PATH5), [1, 3, 0, 2, 4])
        self.assertEqual(student.adaptive_degree_attack_order({}), [])
        graph = copy.deepcopy(BRIDGE)
        order = student.adaptive_degree_attack_order(graph)
        self.assertEqual(sorted(order), sorted(BRIDGE))
        self.assertEqual(graph, BRIDGE)


class TestMetrics(unittest.TestCase):

    def test_after_removing_d(self):
        after = {"A": ["B", "C"], "B": ["A", "C"], "C": ["A", "B"], "E": ["F", "G"], "F": ["E", "G"],
                 "G": ["E", "F", "H"], "H": ["G"]}
        m = student.resilience_metrics(after, 8)
        self.assertEqual({k: m[k] for k in ("nodes", "edges", "components", "largest", "isolated")},
                         {"nodes": 7, "edges": 7, "components": 2, "largest": 4, "isolated": 0})
        self.assertAlmostEqual(m["s_initial"], 0.5)
        self.assertAlmostEqual(m["s_remaining"], 4 / 7)
        self.assertAlmostEqual(m["average_degree"], 2.0)

    def test_initial_vs_remaining(self):
        line50 = expected_graph("path_50")
        m = student.resilience_metrics(line50, 100)
        self.assertAlmostEqual(m["s_initial"], 0.5)
        self.assertAlmostEqual(m["s_remaining"], 1.0)

    def test_zero_denominators(self):
        m = student.resilience_metrics({}, 8)
        self.assertEqual((m["s_initial"], m["s_remaining"], m["average_degree"], m["largest"]), (0.0, 0.0, 0.0, 0))
        m = student.resilience_metrics({}, 0)
        self.assertEqual(m["s_initial"], 0.0)
        m = student.resilience_metrics({"A": [], "B": []}, 2)
        self.assertEqual((m["isolated"], m["components"], m["s_initial"]), (2, 2, 0.5))


class TestCurves(unittest.TestCase):

    def test_node_curve_bridge(self):
        rows = student.node_failure_curve(BRIDGE, ["C", "E", "G", "A", "B", "D", "F", "H"], [0, 1, 2, 3, 8])
        self.assertEqual([r["removed"] for r in rows], [0, 1, 2, 3, 8])
        self.assertEqual([r["largest"] for r in rows], [8, 5, 3, 2, 0])
        self.assertEqual([r["components"] for r in rows], [1, 2, 3, 4, 0])
        self.assertEqual([r["isolated"] for r in rows], [0, 0, 1, 3, 0])
        self.assertEqual([r["edges"] for r in rows], [9, 6, 3, 1, 0])
        for r in rows:
            self.assertAlmostEqual(r["removal_rate"], r["removed"] / 8)    # 分母は障害前のノード数
            self.assertAlmostEqual(r["s_initial"], r["largest"] / 8)
        self.assertAlmostEqual(rows[2]["s_remaining"], 0.5)
        self.assertEqual(rows[-1]["s_remaining"], 0.0)

    def test_node_curve_sequential_and_unchanged(self):
        graph = expected_graph("tiny/er_30")
        backup = copy.deepcopy(graph)
        order = expected_shuffle(list(graph), 3)
        rows = student.node_failure_curve(graph, order, list(range(31)))
        self.assertEqual([r["nodes"] for r in rows], list(range(30, -1, -1)))
        largest = [r["largest"] for r in rows]
        self.assertTrue(all(a >= b for a, b in zip(largest, largest[1:])))     # 同じ系列なので増えない
        self.assertEqual(graph, backup)
        with self.assertRaises(ValueError):
            student.node_failure_curve(SQUARE, ["A"], [2])

    def test_initially_disconnected(self):
        """障害の前から非連結なグラフ：0 個除いても S_initial は 1 にならない"""
        rows = student.node_failure_curve(ISLANDS, ["G", "A"], [0, 1, 2])
        self.assertEqual([r["largest"] for r in rows], [3, 3, 3])
        self.assertAlmostEqual(rows[0]["s_initial"], 3 / 7)
        self.assertAlmostEqual(rows[1]["s_remaining"], 3 / 6)        # 孤立ノード G を除いた後
        self.assertEqual([r["isolated"] for r in rows], [1, 0, 0])
        self.assertEqual([r["components"] for r in rows], [3, 2, 2])

    def test_star_center(self):
        star = expected_graph("star_10")
        rows = student.node_failure_curve(star, [0], [1])
        self.assertEqual((rows[0]["largest"], rows[0]["isolated"], rows[0]["components"]), (1, 9, 9))

    def test_edge_list(self):
        self.assertEqual(student.edge_list(SQUARE), [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")])
        for name in netdata.list_networks("tiny"):
            nodes, edges = netdata.load_network(name)
            with self.subTest(network=name):
                self.assertEqual(student.edge_list(expected_graph(f"tiny/{name}")), sorted(edges))
        self.assertEqual(student.edge_list({1: [], 2: []}), [])

    def test_edge_curve(self):
        rows = student.edge_failure_curve(SQUARE, [("A", "B"), ("C", "D")], [0, 1, 2])
        self.assertEqual([(r["removal_rate"], r["largest"], r["components"], r["nodes"]) for r in rows],
                         [(0.0, 4, 1, 4), (0.25, 4, 1, 4), (0.5, 2, 2, 4)])
        self.assertAlmostEqual(rows[2]["s_initial"], 0.5)
        cycle = expected_graph("cycle_10")
        rows = student.edge_failure_curve(cycle, [(0, 1), (4, 5)], [1, 2])
        self.assertEqual([r["largest"] for r in rows], [10, 6])     # リングは 1 本では分断されない。2 本で 4 と 6 に分かれる
        self.assertAlmostEqual(rows[1]["removal_rate"], 0.2)        # 分母は障害前のエッジ数
        rows = student.edge_failure_curve(BRIDGE, [("C", "D"), ("G", "H"), ("A", "B")], [3])
        self.assertAlmostEqual(rows[0]["removal_rate"], 3 / 9)       # ノード 8・エッジ 9。分母はエッジ数
        self.assertEqual((rows[0]["nodes"], rows[0]["components"], rows[0]["isolated"]), (8, 3, 1))
        with self.assertRaises(ValueError):
            student.edge_failure_curve(SQUARE, [("A", "B")], [3])


class TestSummary(unittest.TestCase):

    def test_summary(self):
        s = student.graph_summary(ISLANDS)
        self.assertEqual({k: s[k] for k in ("nodes", "edges", "components", "largest")},
                         {"nodes": 7, "edges": 5, "components": 3, "largest": 3})
        self.assertAlmostEqual(s["average_degree"], 10 / 7)
        self.assertAlmostEqual(s["density"], 10 / 42)
        self.assertAlmostEqual(student.graph_summary(expected_graph("complete_8"))["density"], 1.0)
        s = student.graph_summary({0: []})
        self.assertEqual((s["density"], s["average_degree"]), (0.0, 0.0))
        s = student.graph_summary({})
        self.assertEqual((s["nodes"], s["density"], s["largest"]), (0, 0.0, 0))

    def test_small_networks_edges(self):
        for name, edges in [("grid_20x20", 760), ("er_400", 800), ("ws_400", 800), ("ba_400", 796)]:
            with self.subTest(network=name):
                s = student.graph_summary(expected_graph(f"small/{name}"))
                self.assertEqual((s["nodes"], s["edges"]), (400, edges))


if __name__ == "__main__":
    unittest.main()
