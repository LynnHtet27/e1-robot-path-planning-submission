"""A-1：Level 1（線形探索・二分探索・最悪の探索回数）のテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_basic_search -v
期待値は手で数えた値（リテラル）と、「返った添字の値が探索値と同じか」という性質で決めている。
"""

import unittest

from tests.notebook_tasks import student

MINI = [7, 3, 9, 3, 5, 1, 8]                                   # 未整列・重複あり
SORTED_MINI = [4, 9, 13, 18, 22, 27, 31, 35, 42, 48, 56]       # 11 個
# 要素数 n → 二分探索の最悪の探索回数（⌊log2 n⌋ + 1、n = 0 は 0。手で求めた値）
WORST = {0: 0, 1: 1, 2: 2, 3: 2, 4: 3, 5: 3, 7: 3, 8: 4, 15: 4, 16: 5, 31: 5, 32: 6,
         100: 7, 1000: 10, 1023: 10, 1024: 11, 1_000_000: 20}


class TestSeqSearchCount(unittest.TestCase):

    def test_values(self):
        self.assertEqual(student.seq_search_count(MINI, 7), (0, 1))
        self.assertEqual(student.seq_search_count(MINI, 3), (1, 2))      # 最初の一致位置
        self.assertEqual(student.seq_search_count(MINI, 8), (6, 7))
        self.assertEqual(student.seq_search_count(MINI, 4), (-1, 7))     # 失敗は全部調べる
        self.assertEqual(student.seq_search_count([], 4), (-1, 0))
        self.assertEqual(student.seq_search_count(["b", "a"], "a"), (1, 2))

    def test_every_position(self):
        data = [10 * k for k in range(30)]
        for i, key in enumerate(data):
            with self.subTest(key=key):
                self.assertEqual(student.seq_search_count(data, key), (i, i + 1))

    def test_does_not_modify(self):
        data = list(MINI)
        student.seq_search_count(data, 1)
        self.assertEqual(data, MINI)


class TestBinSearchCount(unittest.TestCase):

    def test_values(self):
        self.assertEqual(student.bin_search_count(SORTED_MINI, 35), (7, 4))
        self.assertEqual(student.bin_search_count(SORTED_MINI, 6), (-1, 4))
        self.assertEqual(student.bin_search_count(SORTED_MINI, 27), (5, 1))
        self.assertEqual(student.bin_search_count(SORTED_MINI, 13), (2, 2))   # pc = 5 → 2
        self.assertEqual(student.bin_search_count(SORTED_MINI, 56), (10, 4))  # pc = 5, 8, 9, 10
        self.assertEqual(student.bin_search_count(SORTED_MINI, 60), (-1, 4))
        self.assertEqual(student.bin_search_count(SORTED_MINI, 1), (-1, 3))   # pc = 5, 2, 0
        self.assertEqual(student.bin_search_count([], 4), (-1, 0))
        self.assertEqual(student.bin_search_count([5], 5), (0, 1))
        self.assertEqual(student.bin_search_count([5], 7), (-1, 1))
        self.assertEqual(student.bin_search_count([5, 9], 9), (1, 2))         # pc = 0 → 1

    def test_found_index_is_correct(self):
        for n in [1, 2, 3, 10, 64, 100]:
            data = list(range(0, 3 * n, 3))
            for key in range(-2, 3 * n + 2):
                with self.subTest(n=n, key=key):
                    index, count = student.bin_search_count(data, key)
                    if key % 3 == 0 and 0 <= key < 3 * n:
                        self.assertEqual(data[index], key)
                    else:
                        self.assertEqual(index, -1)
                    self.assertGreaterEqual(count, 1)
                    self.assertLessEqual(count, WORST.get(n, n.bit_length()))

    def test_worst_case_reached(self):
        for n in [1, 2, 3, 4, 7, 8, 15, 16, 100, 1000]:
            data = list(range(n))
            with self.subTest(n=n):
                largest = max(student.bin_search_count(data, k)[1] for k in [x / 2 for x in range(-1, 2 * n + 1)])
                self.assertEqual(largest, WORST[n])

    def test_duplicates(self):
        data = [1, 3, 3, 3, 5]
        index, _ = student.bin_search_count(data, 3)
        self.assertIn(index, (1, 2, 3))

    def test_does_not_modify(self):
        data = list(SORTED_MINI)
        student.bin_search_count(data, 6)
        self.assertEqual(data, SORTED_MINI)


class TestBinaryWorstCount(unittest.TestCase):

    def test_values(self):
        for n, expected in WORST.items():
            with self.subTest(n=n):
                self.assertEqual(student.binary_worst_count(n), expected)

    def test_large_power_of_two(self):
        self.assertEqual(student.binary_worst_count(2 ** 50 - 1), 50)      # 浮動小数点の誤差に注意
        self.assertEqual(student.binary_worst_count(2 ** 50), 51)

    def test_invalid(self):
        for n in [-1, 2.5, "8", None]:
            with self.subTest(n=n), self.assertRaises(ValueError):
                student.binary_worst_count(n)


if __name__ == "__main__":
    unittest.main()
