"""A-1：Level 2（探索戦略の総時間・損益分岐点）のテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_strategy -v
"""

import unittest

from tests.notebook_tasks import student


class TestStrategyTotalTimes(unittest.TestCase):

    def test_values(self):
        a, b = student.strategy_total_times(10, 0.01, 0.001, 0.0001)
        self.assertAlmostEqual(a, 0.01)
        self.assertAlmostEqual(b, 0.011)
        self.assertEqual(student.strategy_total_times(0, 2.0, 1.0, 0.5), (0.0, 2.0))
        self.assertEqual(student.strategy_total_times(4, 3.0, 2.0, 1.0), (8.0, 7.0))

    def test_invalid(self):
        for args in [(-1, 1.0, 1.0, 1.0), (1.5, 1.0, 1.0, 1.0), (1, -1.0, 1.0, 1.0), (1, 1.0, -1.0, 1.0), (1, 1.0, 1.0, -0.1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.strategy_total_times(*args)


class TestBreakEvenQueries(unittest.TestCase):

    def test_values(self):
        r = student.break_even_queries(0.01, 0.001, 0.0001)
        self.assertAlmostEqual(r["q_star"], 0.01 / 0.0009)
        self.assertEqual(r["min_q"], 12)
        self.assertEqual(student.break_even_queries(4.0, 2.0, 1.0), {"q_star": 4.0, "min_q": 5})   # ちょうど整数
        self.assertEqual(student.break_even_queries(3.0, 2.0, 1.0), {"q_star": 3.0, "min_q": 4})
        self.assertEqual(student.break_even_queries(0.0, 2.0, 1.0), {"q_star": 0.0, "min_q": 1})
        self.assertEqual(student.break_even_queries(2.5, 2.0, 1.0), {"q_star": 2.5, "min_q": 3})

    def test_min_q_is_really_better(self):
        for t_sort, t_lin, t_bin in [(5.0, 2.0, 1.0), (0.37, 0.004, 0.0003), (1.0, 3.0, 0.5)]:
            r = student.break_even_queries(t_sort, t_lin, t_bin)
            q = r["min_q"]
            with self.subTest(t=(t_sort, t_lin, t_bin)):
                self.assertGreater(q * t_lin, t_sort + q * t_bin)                    # q 回なら B が有利
                self.assertLessEqual((q - 1) * t_lin, t_sort + (q - 1) * t_bin + 1e-12)   # q − 1 回では有利でない

    def test_no_break_even(self):
        none = {"q_star": None, "min_q": None}
        self.assertEqual(student.break_even_queries(1.0, 1.0, 2.0), none)
        self.assertEqual(student.break_even_queries(1.0, 1.0, 1.0), none)          # 0 で割らない
        self.assertEqual(student.break_even_queries(0.0, 0.0, 0.0), none)

    def test_invalid(self):
        for args in [(-1.0, 2.0, 1.0), (1.0, -2.0, 1.0), (1.0, 2.0, -1.0)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                student.break_even_queries(*args)


if __name__ == "__main__":
    unittest.main()
