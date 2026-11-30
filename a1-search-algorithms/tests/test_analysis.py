"""A-1：Level 2（多数の探索の集計 search_stats）のテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_analysis -v
"""

import unittest

import searchdata
from tests.notebook_tasks import student


class TestSearchStats(unittest.TestCase):

    def test_linear(self):
        stats = student.search_stats(student.seq_search_count, [7, 3, 9], [7, 9, 4])
        self.assertEqual(stats["queries"], 3)
        self.assertEqual(stats["found"], 2)
        self.assertAlmostEqual(stats["success_rate"], 2 / 3)
        self.assertEqual(stats["total_count"], 7)          # 1 + 3 + 3
        self.assertAlmostEqual(stats["mean_count"], 7 / 3)
        self.assertEqual(stats["max_count"], 3)

    def test_binary(self):
        data = [4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56]
        stats = student.search_stats(student.bin_search_count, data, [27, 35, 6])   # 1 + 4 + 4 回
        self.assertEqual((stats["found"], stats["total_count"], stats["max_count"]), (2, 9, 4))

    def test_empty_queries(self):
        self.assertEqual(student.search_stats(student.seq_search_count, [1, 2], []),
                         {"queries": 0, "found": 0, "success_rate": 0.0, "total_count": 0,
                          "mean_count": 0.0, "max_count": 0})

    def test_linear_average_every_key(self):
        n = 200
        data = searchdata.sorted_unique(n)
        stats = student.search_stats(student.seq_search_count, data, list(data))       # すべての値を 1 回ずつ
        self.assertAlmostEqual(stats["mean_count"], (n + 1) / 2)                        # 理論値と完全に一致する
        miss = student.search_stats(student.seq_search_count, data, [1, 3, 5])
        self.assertEqual((miss["found"], miss["mean_count"]), (0, n))

    def test_uses_given_function(self):
        calls = []

        def fake(a, key):
            calls.append(key)
            return (0, 5) if key == "x" else (-1, 2)

        stats = student.search_stats(fake, ["x"], ["x", "y", "x"])
        self.assertEqual(calls, ["x", "y", "x"])
        self.assertEqual((stats["found"], stats["total_count"], stats["max_count"]), (2, 12, 5))


if __name__ == "__main__":
    unittest.main()
