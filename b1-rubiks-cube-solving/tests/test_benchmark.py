"""B-1：性能測定（benchmark.py）・状態数（state_space.py）・動作確認（checker.py）のテスト【教員提供】

実行（b1-rubiks-cube-solving ディレクトリで）:  python -m unittest tests.test_benchmark -v
学生の search.py を使わないので、未実装のままでもすべて成功します。
"""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

import benchmark
import checker
import cube
import state_space
from search_common import DEPTH_LIMIT, NODE_LIMIT, SOLVED, SearchMonitor, check_limits


def one_move_search(start, moves, max_depth=1, max_nodes=100, timeout_seconds=1.0):
    """テスト用の小さな探索（1 手で解けるかだけを調べる）"""
    monitor = SearchMonitor("OneMove", max_nodes, timeout_seconds)
    monitor.on_expand(0)
    for move in moves:
        monitor.on_generate()
        if cube.apply_move(start, move) == cube.solved_state(cube.cube_size(start)):
            return monitor.finish(SOLVED, [move], visited=monitor.generated + 1)
    return monitor.finish(DEPTH_LIMIT, visited=monitor.generated + 1)


def wrong_search(start, moves, **kwargs):
    return SearchMonitor("Wrong").finish(SOLVED, ["U"], visited=1)


def not_implemented(start, moves, **kwargs):
    raise NotImplementedError("学生実装課題")


class TestScrambleCases(unittest.TestCase):

    def test_cases_are_valid(self):
        cases = benchmark.load_scramble_cases()
        ids = [c["id"] for c in cases]
        self.assertEqual(len(ids), len(set(ids)))
        for case in cases:
            with self.subTest(case=case["id"]):
                moves = cube.parse_moves(case["scramble"])
                self.assertEqual(len(moves), case["scramble_length"])
                self.assertIn(case["size"], (2, 3))
                self.assertTrue(set(moves) <= set(cube.default_moves(case["size"])))
                if case["optimal_htm"] is not None:
                    self.assertLessEqual(case["optimal_htm"], case["scramble_length"])
                    self.assertTrue(case["verified_by"])

    def test_scramble_length_differs_from_optimal(self):
        case = benchmark.find_case("two_same_face")
        self.assertEqual((case["scramble_length"], case["optimal_htm"]), (2, 1))

    def test_same_state_pairs(self):
        import json
        data = json.loads(benchmark.CASES_PATH.read_text(encoding="utf-8"))
        for pair in data["same_state_pairs"]:
            with self.subTest(pair=pair["a"][:20]):
                self.assertEqual(cube.scramble(pair["a"]), cube.scramble(pair["b"]))

    def test_seeded_case_is_reproducible(self):
        case = benchmark.find_case("random8_seed2026")
        self.assertEqual(case["scramble"].split(), cube.random_scramble(8, seed=2026))


class TestRunBenchmark(unittest.TestCase):

    def run_quiet(self, *args, **kwargs):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rows = benchmark.run_benchmark(*args, **kwargs)
        return rows, out.getvalue()

    def test_rows(self):
        cases = [benchmark.find_case("one_R"), benchmark.find_case("two_R_U")]
        rows, _ = self.run_quiet({"OneMove": one_move_search}, cases, repeat=2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(set(rows[0]), set(benchmark.COLUMNS))
        self.assertEqual((rows[0]["status"], rows[0]["solution_length"], rows[0]["verified"]), (SOLVED, 1, True))
        self.assertEqual(rows[0]["move_set"], "3x3x3-HTM")
        self.assertEqual((rows[1]["status"], rows[1]["verified"]), (DEPTH_LIMIT, None))

    def test_not_implemented_is_skipped(self):
        rows, out = self.run_quiet({"X": not_implemented, "OneMove": one_move_search}, [benchmark.find_case("one_R")])
        self.assertEqual([r["algorithm"] for r in rows], ["OneMove"])
        self.assertIn("[未実装]", out)

    def test_wrong_solution_is_reported(self):
        rows, out = self.run_quiet({"Wrong": wrong_search}, [benchmark.find_case("one_R")], repeat=1)
        self.assertIs(rows[0]["verified"], False)
        self.assertIn("[NG]", out)

    def test_table_and_csv(self):
        rows, _ = self.run_quiet({"OneMove": one_move_search}, [benchmark.find_case("one_U2")], repeat=1)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            benchmark.print_table(rows)
            benchmark.print_table([])
        self.assertIn("one_U2", out.getvalue())
        with tempfile.TemporaryDirectory() as tmp:
            path = benchmark.save_csv(rows, Path(tmp) / "sub" / "result.csv")
            with open(path, encoding="utf-8") as f:
                self.assertEqual(list(csv.DictReader(f))[0]["case_id"], "one_U2")

    def test_peak_memory(self):
        result, peak = benchmark.measure_peak_memory(one_move_search, cube.scramble("R"), cube.ALL_MOVES)
        self.assertEqual(result.solution, ["R'"])
        self.assertGreater(peak, 0)


class TestSearchCommon(unittest.TestCase):

    def test_monitor_limits(self):
        monitor = SearchMonitor("T", max_nodes=3, timeout_seconds=100)
        self.assertIsNone(monitor.stop_reason())
        for _ in range(3):
            monitor.on_generate()
        self.assertEqual(monitor.stop_reason(), NODE_LIMIT)
        monitor = SearchMonitor("T", max_nodes=100, timeout_seconds=1e-9)
        self.assertEqual(monitor.stop_reason(), "time_limit")

    def test_finish(self):
        monitor = SearchMonitor("T")
        monitor.on_expand(0)
        monitor.on_frontier(5)
        monitor.on_frontier(2)
        result = monitor.finish(SOLVED, ["R"], visited=3)
        self.assertEqual((result.expanded, result.max_frontier, result.visited, result.solution_length), (1, 5, 3, 1))
        self.assertIn("解を発見", result.summary())
        with self.assertRaises(ValueError):
            monitor.finish("unknown")
        with self.assertRaises(ValueError):
            monitor.finish(SOLVED)
        self.assertIsNone(monitor.finish(DEPTH_LIMIT, ["R"]).solution)

    def test_check_limits(self):
        check_limits(0, 1, 0.5)
        for args in [(-1, 10, 1), (1.5, 10, 1), (1, 0, 1), (1, 10**9, 1), (1, 10, 0), (1, 10, "1")]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                check_limits(*args)


class TestStateSpace(unittest.TestCase):

    def test_known_values(self):
        self.assertEqual(state_space.states_2x2x2(), 3_674_160)
        self.assertEqual(state_space.states_3x3x3(), 43_252_003_274_489_856_000)
        self.assertEqual(state_space.states_4x4x4(),
                         7_401_196_841_564_901_869_874_093_974_498_574_336_000_000_000)

    def test_colorings_are_larger(self):
        for n, reachable in [(2, state_space.states_2x2x2()), (3, state_space.states_3x3x3())]:
            with self.subTest(n=n):
                self.assertGreater(state_space.sticker_colorings(n), reachable)


class TestChecker(unittest.TestCase):

    def test_four_statuses(self):
        def broken():
            return [][1]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            checker.reset()
            self.assertEqual(checker.check("a", lambda: 1 + 1, 2), "OK")
            self.assertEqual(checker.check("b", lambda: 3, 2), "NG")
            self.assertEqual(checker.check("c", lambda: not_implemented(0, 0), 1), "未実装")
            self.assertEqual(checker.check("d", broken, 1), "エラー")
            self.assertEqual(checker.check("e", lambda: [1, 2], predicate=lambda r: len(r) == 2), "OK")
            self.assertIsNone(checker.run_if_implemented("x", lambda: not_implemented(0, 0)))
            checker.summary()
        text = out.getvalue()
        for mark in ["[OK] a", "[NG] b", "[未実装] c", "[エラー] d", "IndexError", "[スキップ] x", "[OK] 2"]:
            self.assertIn(mark, text)


if __name__ == "__main__":
    unittest.main()
