"""A-1：Level 3（選択）lower_bound・upper_bound・範囲検索・補間探索・ジャンプ探索のテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_bounds -v
選択課題なので、未実装のときはスキップされる。答えの確認に Python の bisect（標準ライブラリ）を使う。
"""

import bisect
import random
import unittest

import searchdata
from tests.notebook_tasks import student

DUP = [1, 3, 3, 3, 5, 8]


class TestBounds(unittest.TestCase):

    def test_lower_bound(self):
        self.assertEqual([student.lower_bound(DUP, k) for k in [0, 1, 2, 3, 4, 5, 8, 9]], [0, 0, 1, 1, 4, 4, 5, 6])
        self.assertEqual(student.lower_bound([], 3), 0)

    def test_upper_bound(self):
        self.assertEqual([student.upper_bound(DUP, k) for k in [0, 1, 2, 3, 4, 5, 8, 9]], [0, 1, 1, 4, 4, 5, 6, 6])
        self.assertEqual(student.upper_bound([], 3), 0)

    def test_bounds_match_bisect(self):
        rng = random.Random(7)
        for _ in range(200):
            data = sorted(rng.randint(0, 20) for _ in range(rng.randint(0, 30)))
            key = rng.randint(-2, 22)
            with self.subTest(data=data, key=key):
                self.assertEqual(student.lower_bound(data, key), bisect.bisect_left(data, key))
                self.assertEqual(student.upper_bound(data, key), bisect.bisect_right(data, key))

    def test_duplicate_count(self):
        data = searchdata.load_tiny("sorted_duplicates_30")
        for key in set(data) | {5, 1000}:
            with self.subTest(key=key):
                self.assertEqual(student.upper_bound(data, key) - student.lower_bound(data, key), data.count(key))


class TestRangeSearch(unittest.TestCase):

    def test_range_search(self):
        self.assertEqual(student.range_search(DUP, 3, 6), [3, 3, 3, 5])
        self.assertEqual(student.range_search(DUP, 1, 8), DUP)
        self.assertEqual(student.range_search(DUP, 6, 7), [])
        self.assertEqual(student.range_search(DUP, 5, 3), [])
        self.assertEqual(student.range_search([], 0, 10), [])

    def test_range_search_matches_filter(self):
        data = searchdata.load_tiny("sorted_duplicates_30")
        for low, high in [(0, 0), (5, 35), (20, 20), (-10, 100), (71, 80)]:
            with self.subTest(low=low, high=high):
                self.assertEqual(student.range_search(data, low, high), [x for x in data if low <= x <= high])


class TestExtendedSearch(unittest.TestCase):

    def test_interpolation_search(self):
        data = searchdata.sorted_unique(100)                 # 0, 2, ..., 198（一様）
        self.assertEqual(student.interpolation_search_count(data, 150), (75, 1))   # 値から位置がぴったり見積もれる
        self.assertEqual(student.interpolation_search_count(data, 151)[0], -1)
        self.assertEqual(student.interpolation_search_count(data, 500)[0], -1)
        self.assertEqual(student.interpolation_search_count([], 1), (-1, 0))
        self.assertEqual(student.interpolation_search_count([4, 4, 4], 4)[0] in (0, 1, 2), True)   # 両端が同じ値でも 0 で割らない

    def test_jump_search(self):
        data = searchdata.sorted_unique(50)
        self.assertEqual([student.jump_search_count(data, k)[0] for k in [0, 48, 98, 99, 200, -1]], [0, 24, 49, -1, -1, -1])
        self.assertEqual(student.jump_search_count([], 1), (-1, 0))

    def test_extended_search_matches_membership(self):
        rng = random.Random(9)
        for _ in range(150):
            data = sorted(rng.randint(0, 50) for _ in range(rng.randint(1, 40)))
            key = rng.randint(-3, 53)
            for name in ["interpolation_search_count", "jump_search_count"]:
                with self.subTest(name=name, data=data, key=key):
                    index, count = getattr(student, name)(data, key)
                    if key in data:
                        self.assertEqual(data[index], key)
                    else:
                        self.assertEqual(index, -1)
                    self.assertLessEqual(count, len(data) + 1)


if __name__ == "__main__":
    unittest.main()
