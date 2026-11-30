"""A-1：教員提供モジュール（searchdata・searchviz・searchcheck）と Tiny データのテスト

実行（a1-search-algorithms ディレクトリで）:  python -m unittest tests.test_data -v
"""

import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import searchcheck
import searchdata
import searchviz


class TestSearchData(unittest.TestCase):

    def test_sorted_unique(self):
        self.assertEqual(searchdata.sorted_unique(5), [0, 2, 4, 6, 8])
        self.assertEqual(searchdata.sorted_unique(0), [])
        with self.assertRaises(ValueError):
            searchdata.sorted_unique(-1)

    def test_shuffled_and_reproducible(self):
        a = searchdata.shuffled_unique(100, seed=1)
        self.assertEqual(sorted(a), searchdata.sorted_unique(100))
        self.assertEqual(a, searchdata.shuffled_unique(100, seed=1))
        self.assertNotEqual(a, searchdata.sorted_unique(100))

    def test_duplicates_and_random(self):
        d = searchdata.sorted_with_duplicates(50, 5, seed=2)
        self.assertEqual(d, sorted(d))
        self.assertLessEqual(set(d), {0, 10, 20, 30, 40})
        r = searchdata.random_integers(30, -5, 5, seed=3)
        self.assertEqual(len(r), 30)
        self.assertTrue(all(-5 <= x <= 5 for x in r))

    def test_queries(self):
        a = searchdata.sorted_unique(100)
        present = set(a)
        self.assertTrue(all(k in present for k in searchdata.make_queries(a, 50, "hit", 1)))
        self.assertTrue(all(k not in present for k in searchdata.make_queries(a, 50, "miss", 1)))
        mixed = searchdata.make_queries(a, 400, "mixed", 1)
        self.assertTrue(120 < sum(k in present for k in mixed) < 280)
        self.assertEqual(searchdata.make_queries(a, 3, "first"), [0, 0, 0])
        self.assertEqual(searchdata.make_queries(a, 2, "middle"), [98, 98])
        self.assertEqual(searchdata.make_queries(a, 2, "last"), [198, 198])
        skewed = searchdata.make_queries(a, 500, "skewed", 2)
        self.assertGreater(sum(k < 20 for k in skewed), 350)
        self.assertEqual(searchdata.make_queries(a, 20, "mixed", 5), searchdata.make_queries(a, 20, "mixed", 5))
        with self.assertRaises(ValueError):
            searchdata.make_queries(a, 1, "unknown")
        with self.assertRaises(ValueError):
            searchdata.make_queries([], 1, "hit")

    def test_theory(self):
        self.assertEqual(searchdata.linear_theory(9)["average_hit"], 5.0)
        self.assertEqual(searchdata.linear_theory(0)["average_hit"], 0.0)
        self.assertEqual(searchdata.linear_expected(1000, 0.5), 750.25)       # (3N+1)/4
        self.assertEqual(searchdata.linear_expected(100_000, 0.5), 75_000.25)
        self.assertEqual(searchdata.linear_expected(9, 1.0), 5.0)
        self.assertEqual(searchdata.linear_expected(9, 0.0), 9)
        with self.assertRaises(ValueError):
            searchdata.linear_expected(9, 1.5)


class TestTinyData(unittest.TestCase):

    def test_files(self):
        self.assertEqual(searchdata.list_tiny(), ["random_integers_100", "sorted_duplicates_30",
                                                  "sorted_unique_20", "unsorted_unique_50"])
        for name in searchdata.list_tiny():
            raw = json.loads((Path(searchdata.DATA_DIR) / "tiny" / f"{name}.json").read_text(encoding="utf-8"))
            self.assertIn("description", raw)
            self.assertTrue(all(isinstance(x, int) for x in raw["values"]))

    def test_contents(self):
        self.assertEqual(searchdata.load_tiny("sorted_unique_20"), list(range(0, 40, 2)))
        dup = searchdata.load_tiny("sorted_duplicates_30")
        self.assertEqual((len(dup), dup == sorted(dup), len(set(dup)) < 30), (30, True, True))
        unsorted = searchdata.load_tiny("unsorted_unique_50")
        self.assertEqual(sorted(unsorted), list(range(0, 100, 2)))
        self.assertNotEqual(unsorted, sorted(unsorted))
        self.assertEqual(len(searchdata.load_tiny("random_integers_100")), 100)
        with self.assertRaises(FileNotFoundError):
            searchdata.load_tiny("nothing")


class TestTeacherModules(unittest.TestCase):

    def test_check_detects_mutation(self):
        searchcheck.reset()
        with redirect_stdout(io.StringIO()) as out:
            searchcheck.check("ok", lambda a: len(a), ([1, 2],), 2)
            searchcheck.check("mutate", lambda a: a.sort(), ([2, 1],), None)
        text = out.getvalue()
        self.assertIn("[OK] ok", text)
        self.assertIn("[NG]", text)

    def test_viz_text(self):
        with redirect_stdout(io.StringIO()) as out:
            searchviz.show_range_steps([1, 2, 3], 3, [(0, 1, 2), (2, 2, 2)])
            searchviz.show_checked([5, 6], 2, False)
        self.assertIn("pl=2 pc=2 pr=2", out.getvalue())
        self.assertIn("探索回数 2", out.getvalue())


if __name__ == "__main__":
    unittest.main()
