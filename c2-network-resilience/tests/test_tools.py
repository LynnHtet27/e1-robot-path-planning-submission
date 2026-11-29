"""C-2：教員提供コード（netdata・netviz・netcheck・netbench）とデータのテスト

学生の関数を使わないので、何も実装していなくてもすべて成功する。
実行（c2-network-resilience ディレクトリで）:  python -m unittest tests.test_tools -v
"""

import contextlib
import io
import json
import os
import tempfile
import unittest
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")      # テストでは図を画面に出さない
warnings.filterwarnings("ignore", message=".*non-interactive.*")

import netbench  # noqa: E402
import netcheck  # noqa: E402
import netdata  # noqa: E402
import netviz  # noqa: E402

EXPECTED = json.loads((Path(__file__).resolve().parent / "data" / "expected_graphs.json").read_text(encoding="utf-8"))


def assert_simple(test, nodes, edges):
    """自己ループ・重複エッジがなく、端がノード一覧にあり、(小, 大) の順に並んでいる"""
    test.assertEqual(len(nodes), len(set(nodes)))
    node_set = set(nodes)
    for u, v in edges:
        test.assertNotEqual(u, v)
        test.assertLess(u, v)
        test.assertIn(u, node_set)
        test.assertIn(v, node_set)
    test.assertEqual(len(edges), len(set(edges)))
    test.assertEqual(edges, sorted(edges))


class TestGenerators(unittest.TestCase):

    def test_regular(self):
        self.assertEqual(netdata.path_graph(5), ([0, 1, 2, 3, 4], [(0, 1), (1, 2), (2, 3), (3, 4)]))
        self.assertEqual(netdata.cycle_graph(4)[1], [(0, 1), (0, 3), (1, 2), (2, 3)])
        self.assertEqual(netdata.star_graph(4)[1], [(0, 1), (0, 2), (0, 3)])
        self.assertEqual(len(netdata.grid_graph(3, 4)[1]), 3 * 3 + 4 * 2)
        self.assertEqual(len(netdata.complete_graph(7)[1]), 21)
        self.assertEqual(netdata.path_graph(0), ([], []))
        self.assertEqual(netdata.path_graph(1), ([0], []))
        with self.assertRaises(ValueError):
            netdata.cycle_graph(2)

    def test_grid_neighbors(self):
        nodes, edges = netdata.grid_graph(3, 3)
        self.assertEqual(edges, [(0, 1), (0, 3), (1, 2), (1, 4), (2, 5), (3, 4), (3, 6), (4, 5), (4, 7), (5, 8), (6, 7), (7, 8)])

    def test_random_models(self):
        for nodes, edges in [netdata.random_gnp(60, 0.1, seed=1), netdata.random_gnm(60, 90, seed=1),
                             netdata.watts_strogatz(60, 4, 0.3, seed=1), netdata.barabasi_albert(60, 3, seed=1)]:
            assert_simple(self, nodes, edges)
        self.assertEqual(len(netdata.random_gnm(60, 90, seed=1)[1]), 90)
        self.assertEqual(len(netdata.watts_strogatz(60, 4, 0.3, seed=1)[1]), 120)        # n × k / 2
        self.assertEqual(len(netdata.barabasi_albert(60, 3, seed=1)[1]), 3 * (60 - 3))   # m × (n − m)
        self.assertEqual(netdata.random_gnp(40, 0.2, seed=5), netdata.random_gnp(40, 0.2, seed=5))
        self.assertNotEqual(netdata.random_gnm(40, 50, seed=5), netdata.random_gnm(40, 50, seed=6))
        self.assertEqual(netdata.watts_strogatz(20, 4, 0.0, seed=1)[1],
                         sorted({(min(i, (i + j) % 20), max(i, (i + j) % 20)) for i in range(20) for j in (1, 2)}))
        with self.assertRaises(ValueError):
            netdata.watts_strogatz(10, 3, 0.1, seed=1)
        with self.assertRaises(ValueError):
            netdata.random_gnm(4, 7, seed=1)

    def test_ba_has_hubs(self):
        nodes, edges = netdata.barabasi_albert(400, 2, seed=203)
        degree = Counter(x for e in edges for x in e)
        self.assertGreaterEqual(max(degree.values()), 20)       # 平均次数は約 4。ハブができる
        self.assertEqual(min(degree.values()), 2)


class TestDatasets(unittest.TestCase):

    def test_lists(self):
        self.assertEqual(netdata.list_networks("tiny"),
                         ["ba_30", "complete_8", "cycle_10", "er_30", "grid_4x5", "islands_12", "path_10", "star_10", "ws_30"])
        self.assertEqual(netdata.list_networks("small"), ["ba_400", "er_400", "grid_20x20", "ws_400"])

    def test_files_are_simple_and_match_expectations(self):
        for size in ("tiny", "small"):
            for name in netdata.list_networks(size):
                with self.subTest(network=f"{size}/{name}"):
                    nodes, edges = netdata.load_network(name, size)
                    assert_simple(self, nodes, edges)
                    expected = EXPECTED["graphs"][f"{size}/{name}"]
                    self.assertEqual([v for v, _ in expected], nodes)
                    self.assertEqual(sum(len(adj) for _, adj in expected), 2 * len(edges))

    def test_files_reproduce_from_generators(self):
        self.assertEqual(netdata.load_network("er_400", "small"), netdata.random_gnm(400, 800, seed=201))
        self.assertEqual(netdata.load_network("ws_400", "small"), netdata.watts_strogatz(400, 4, 0.1, seed=202))
        self.assertEqual(netdata.load_network("ba_400", "small"), netdata.barabasi_albert(400, 2, seed=203))
        self.assertEqual(netdata.load_network("ba_30"), netdata.barabasi_albert(30, 2, seed=103))

    def test_isolated_nodes_kept(self):
        nodes, edges = netdata.load_network("islands_12")
        self.assertEqual(len(nodes), 12)
        self.assertEqual(sorted(set(nodes) - {x for e in edges for x in e}), [9, 10, 11])

    def test_roundtrip_and_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            netdata.save_network(["A", "B", "C"], [("A", "B")], tmp, "x")
            original_dir = netdata.DATA_DIR
            try:
                netdata.DATA_DIR = Path(tmp).parent
                self.assertEqual(netdata.load_network("x", Path(tmp).name), (["A", "B", "C"], [("A", "B")]))
            finally:
                netdata.DATA_DIR = original_dir
        with self.assertRaises(FileNotFoundError):
            netdata.load_network("no_such_network")

    def test_edge_stats(self):
        self.assertEqual(netdata.edge_stats(*netdata.load_network("islands_12")),
                         {"nodes": 12, "edges": 8, "average_degree": 16 / 12, "max_degree": 2, "isolated": 3})
        stats = netdata.edge_stats(*netdata.load_network("er_400", "small"))
        self.assertEqual((stats["edges"], stats["max_degree"], stats["isolated"]), (800, 10, 9))
        self.assertEqual(netdata.edge_stats([], [])["average_degree"], 0.0)

    def test_mini(self):
        nodes, edges = netdata.mini_graph("bridge")
        self.assertEqual((len(nodes), len(edges)), (8, 9))
        nodes.append("Z")
        self.assertEqual(len(netdata.mini_graph("bridge")[0]), 8)       # コピーを返す
        self.assertIn("平均次数 2.25", netdata.describe(*netdata.mini_graph("bridge")))


class TestViz(unittest.TestCase):

    def test_layouts(self):
        pos = netviz.layout_circle(["A", "B", "C", "D"])
        self.assertEqual(len(pos), 4)
        self.assertEqual(netviz.layout_grid(list(range(6)), 3)[4], (1, -1))
        nodes, edges = netdata.mini_graph("bridge")
        self.assertEqual(netviz.layout_spring(nodes, edges, seed=1), netviz.layout_spring(nodes, edges, seed=1))

    def test_draw_and_plot_do_not_fail(self):
        nodes, edges = netdata.mini_graph("bridge")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            netviz.draw_graph(nodes, edges, title="t", groups=[["A", "B"], ["C"]], removed_nodes=["Z"])
            netviz.draw_graph(*netdata.grid_graph(20, 20))              # 上限を超えるので描かない
            netviz.plot_curves({"a": ([0, 0.5], [1, 0.4])}, title="c")
            netviz.plot_curves({})
        self.assertIn("表示しない", out.getvalue())
        self.assertIn(netviz.label("ja", "en"), ("ja", "en"))


class TestCheck(unittest.TestCase):

    def test_statuses(self):
        def mutate(graph):
            graph["A"].append("Z")
            return 1

        def not_yet(x):
            raise NotImplementedError("学生実装課題")

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            netcheck.reset()
            results = [netcheck.check("ok", len, ([1, 2],), 2),
                       netcheck.check("ng", len, ([1, 2],), 3),
                       netcheck.check("todo", not_yet, (1,), 1),
                       netcheck.check("err", lambda x: x[5], ([1],), 1),
                       netcheck.check("mutate", mutate, ({"A": []},), 1),
                       netcheck.check("float", lambda: 0.1 + 0.2, (), 0.3),
                       netcheck.check("tuple vs list", lambda: (1, 2), (), [1, 2]),
                       netcheck.check_raises("raises", int, ("x",), ValueError),
                       netcheck.check_raises("no raise", int, ("1",), ValueError),
                       netcheck.check_raises("todo2", not_yet, (1,), ValueError)]
            self.assertIsNone(netcheck.run_if_implemented(not_yet, 1))
            self.assertEqual(netcheck.run_if_implemented(len, [1]), 1)
            netcheck.summary()
        self.assertEqual(results, ["OK", "NG", "未実装", "エラー", "NG", "OK", "NG", "OK", "NG", "未実装"])
        text = out.getvalue()
        self.assertIn("書き換えられています", text)
        self.assertIn("IndexError", text)
        self.assertIn("[スキップ]", text)
        with self.assertRaises(NotImplementedError):
            netcheck.todo(None)
        self.assertEqual(netcheck.todo(3), 3)


class TestBench(unittest.TestCase):

    def test_timed_and_summary(self):
        result, seconds = netbench.timed(sum, [1, 2, 3], repeat=3)
        self.assertEqual(result, 6)
        self.assertGreaterEqual(seconds, 0)
        s = netbench.summarize([1, 2, 3, 4])
        self.assertEqual((s["n"], s["mean"], s["median"], s["min"], s["max"]), (4, 2.5, 2.5, 1, 4))
        self.assertAlmostEqual(s["iqr"], 1.5)
        self.assertEqual(netbench.summarize([5])["stdev"], 0.0)
        with self.assertRaises(ValueError):
            netbench.summarize([])
        with self.assertRaises(ValueError):
            netbench.check_size(netbench.MAX_BENCH_NODES + 1)
        made = []
        seconds = netbench.timed_with_setup(lambda: made.append(1) or [1, 2, 3], lambda data: data.pop(0), repeat=4)
        self.assertEqual(len(made), 4)                     # 毎回作り直す
        self.assertGreaterEqual(seconds, 0)
        with self.assertRaises(ValueError):
            netbench.timed_with_setup(list, len, repeat=0)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            netbench.print_table([{"a": 1, "b": 0.5}])
            netbench.print_table([])
        self.assertIn("0.5000", out.getvalue())


if __name__ == "__main__":
    unittest.main()
