"""C-4：教員提供の測定（bcbench）・動作確認（bccheck）・表示（bcviz）のテスト（学生の関数を使わない）

実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_benchmark -v
"""

import contextlib
import io
import os
import unittest
import warnings

os.environ.setdefault("MPLBACKEND", "Agg")
warnings.filterwarnings("ignore", message=".*non-interactive.*")

import bcbench  # noqa: E402
import bccheck  # noqa: E402
import bcdata  # noqa: E402
import bcviz  # noqa: E402


def fake_mine(block, difficulty, max_attempts):
    """テスト用：試行回数が block["k"] の偽のマイニング（k が上限を超えたら打ち切り）"""
    k = block["k"]
    if k <= max_attempts:
        return {"success": True, "block": block, "nonce": k - 1, "attempts": k, "elapsed": 0.001}
    return {"success": False, "block": None, "nonce": None, "attempts": max_attempts, "elapsed": 0.002}


class TestMiningExperiment(unittest.TestCase):

    def test_aggregation_and_censoring(self):
        ks = {0: 10, 1: 30, 2: 500}                               # seed ごとの試行回数
        rows = bcbench.run_mining_experiment(fake_mine, lambda s: {"k": ks[s]}, [1], 3, 100, seed=0)
        row = rows[0]
        self.assertEqual((row["difficulty"], row["trials"], row["successes"], row["censored"]), (1, 3, 2, 1))
        self.assertEqual(row["total_attempts"], 10 + 30 + 100)
        self.assertAlmostEqual(row["success_rate"], 2 / 3)
        self.assertEqual(row["mean_attempts_ok"], 20)             # 成功した 10・30 の平均（打ち切りの分は入らない）
        self.assertEqual(row["estimated_expected"], (10 + 30 + 100) / 2)   # 打ち切りも含めた推定値
        self.assertEqual(row["theory_expected"], 16)
        self.assertAlmostEqual(row["total_seconds"], 0.004)

    def test_all_censored_and_limits(self):
        row = bcbench.run_mining_experiment(fake_mine, lambda s: {"k": 1000}, [0], 2, 5)[0]
        self.assertEqual((row["success_rate"], row["estimated_expected"], row["mean_attempts_ok"]), (0.0, None, None))
        for args in [([5], 1, 10), ([0], 0, 10), ([0], 1, 0), ([0], 1, bcbench.MAX_EXPERIMENT_ATTEMPTS + 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                bcbench.run_mining_experiment(fake_mine, lambda s: {"k": 1}, *args)


class TestBenchTools(unittest.TestCase):

    def test_timing_and_summary(self):
        result, seconds = bcbench.timed(sum, [1, 2, 3], repeat=3)
        self.assertEqual(result, 6)
        self.assertGreaterEqual(seconds, 0)
        made = []
        bcbench.timed_with_setup(lambda: made.append(1) or [1, 2], lambda d: d.pop(0), repeat=4)
        self.assertEqual(len(made), 4)
        s = bcbench.summarize([1, 2, 3, 4])
        self.assertEqual((s["mean"], s["median"], s["min"], s["max"]), (2.5, 2.5, 1, 4))
        with self.assertRaises(ValueError):
            bcbench.summarize([])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bcbench.print_table([{"a": 1, "b": 0.5, "c": None}])
            bcbench.print_table([])
        self.assertIn("0.5000", out.getvalue())

    def test_merkle_theory(self):
        t = bcbench.merkle_theory(1024)
        self.assertEqual((t["height"], t["leaves"], t["internal_nodes"], t["hashes_build"], t["hashes_verify_proof"],
                          t["hashes_update"], t["proof_bytes"]), (10, 1024, 1023, 2047, 11, 11, 320))
        for n in (4, 16, 64, 256):
            with self.subTest(n=n):
                t = bcbench.merkle_theory(n)
                self.assertEqual(t["hashes_build"], t["leaves"] + t["internal_nodes"])
                self.assertEqual(2 ** t["height"], n)
        one = bcbench.merkle_theory(1)                                   # N = 1：葉が Root、Proof は空
        self.assertEqual((one["height"], one["hashes_build"], one["hashes_verify_proof"], one["proof_bytes"]), (0, 1, 1, 0))
        for bad in (0, 6, 12, -4, 2.0):                                  # 0 個・2 のべき乗でない数は扱わない
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                bcbench.merkle_theory(bad)


class TestCheck(unittest.TestCase):

    def test_statuses(self):
        def mutate(block):
            block["nonce"] = 99
            return 1

        def not_yet(x):
            raise NotImplementedError("学生実装課題")

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bccheck.reset()
            results = [bccheck.check("ok", len, ([1, 2],), 2), bccheck.check("ng", len, ([1],), 3),
                       bccheck.check("todo", not_yet, (1,), 1), bccheck.check("err", lambda x: x[5], ([1],), 1),
                       bccheck.check("mutate", mutate, ({"nonce": 0},), 1),
                       bccheck.check_raises("raises", int, ("x",), ValueError),
                       bccheck.check_raises("no raise", int, ("1",), ValueError)]
            self.assertIsNone(bccheck.run_if_implemented(not_yet, 1))
            bccheck.summary()
        self.assertEqual(results, ["OK", "NG", "未実装", "エラー", "NG", "OK", "NG"])
        self.assertIn("書き換えられています", out.getvalue())
        self.assertIn("[スキップ]", out.getvalue())


class TestViz(unittest.TestCase):

    def test_show_and_draw(self):
        chain = bcdata.load_json("chain_tampered_rehash_one")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bcviz.show_chain(chain, [3])
            bcviz.show_chain([])
            bcviz.draw_chain(chain, [3], title="t")
            bcviz.draw_chain(bcdata.load_json("chain_valid") * 3)          # 上限を超えるので文字で表示
            bcviz.plot_curves({"a": ([0, 1], [1, None])}, logy=True)
            bcviz.plot_curves({})
        text = out.getvalue()
        self.assertIn("✗ 不整合", text)
        self.assertIn("つながっていない", text)
        self.assertIn(bcviz.label("ja", "en"), ("ja", "en"))


if __name__ == "__main__":
    unittest.main()
