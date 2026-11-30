"""A-1：測定・検証の補助（searchbench）のテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_benchmark -v
探索関数には Python の標準の処理（in・list.index・bisect）を使う（学生課題の答えは使わない）。
"""

import bisect
import unittest

import searchbench
import searchdata


def std_linear(a, key):
    return a.index(key) if key in a else -1


def std_binary(a, key):
    i = bisect.bisect_left(a, key)
    return i if i < len(a) and a[i] == key else -1


class TestBench(unittest.TestCase):

    def test_timed_and_summary(self):
        result, seconds = searchbench.timed(sum, [1, 2, 3], repeat=3)
        self.assertEqual(result, 6)
        self.assertGreaterEqual(seconds, 0)

    def test_check_results(self):
        a = [5, 1, 5, 3]
        self.assertTrue(searchbench.check_results(a, [5, 3, 4], [2, 3, -1]))       # どちらの 5 の位置でも正しい
        self.assertTrue(searchbench.check_results(a, [1], [(1, 2)]))                # (添字, 回数) の形
        self.assertFalse(searchbench.check_results(a, [5], [1]))
        self.assertFalse(searchbench.check_results(a, [4], [0]))
        self.assertFalse(searchbench.check_results(a, [5], [-1]))
        self.assertFalse(searchbench.check_results(a, [5, 3], [0]))                # 数が足りない
        self.assertFalse(searchbench.check_results(a, [5], [4]))                    # 範囲外

    def test_time_queries(self):
        a = searchdata.sorted_unique(100)
        self.assertGreater(searchbench.time_queries(std_binary, a, [2, 4, 5]), 0)
        with self.assertRaises(ValueError):
            searchbench.time_queries(std_binary, a, [])

    def test_measure_strategies(self):
        data = searchdata.shuffled_unique(2000, seed=1)
        keys = searchdata.make_queries(data, 20, "mixed", seed=2)
        r = searchbench.measure_strategies(data, keys, std_linear, std_binary)
        self.assertEqual((r["n"], r["q"]), (2000, 20))
        self.assertAlmostEqual(r["b_total"], r["b_sort"] + r["b_search"])
        self.assertEqual(data, searchdata.shuffled_unique(2000, seed=1))           # data は変わらない

    def test_measure_rejects_wrong(self):
        data = searchdata.shuffled_unique(50, seed=1)
        with self.assertRaises(ValueError):
            searchbench.measure_strategies(data, [0, 2], lambda a, k: 0, std_binary)
        with self.assertRaises(ValueError):
            searchbench.measure_strategies(data, [0, 2], std_linear, lambda a, k: -1)

    def test_work_limit(self):
        searchbench.check_work(1000, 1000)
        with self.assertRaises(ValueError):
            searchbench.check_work(1_000_000, 100)
        searchbench.check_work(1_000_000, 100, limit=10 ** 9)


if __name__ == "__main__":
    unittest.main()
