"""B-1：学生実装課題（search.py）のテスト

実行（b1-rubiks-cube-solving ディレクトリで）:  python -m unittest tests.test_search -v
未実装の関数のテストは「skipped（未実装）」になります。失敗（FAIL）やエラー（ERROR）は、実装の誤りです。
"""

import functools
import unittest

import benchmark
import cube
import search
from search_common import DEPTH_LIMIT, NODE_LIMIT, NOT_FOUND, SOLVED, TIME_LIMIT, SearchResult


class _StudentCode:
    """search.py の関数を呼ぶ。NotImplementedError（未実装）が出たら、そのテストを「未実装」としてスキップする。
    （subTest の中でも、未実装はエラーではなくスキップとして数える）
    """

    def __getattr__(self, name):
        func = getattr(search, name)

        @functools.wraps(func)
        def call(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except NotImplementedError:
                raise unittest.SkipTest(f"{name} が未実装") from None
        return call


student = _StudentCode()


def scrambled(moves, n=3):
    return cube.scramble(moves, n)


CASES = {c["id"]: c for c in benchmark.load_scramble_cases()}


class SearchTestBase(unittest.TestCase):

    def assert_valid_solution(self, start, result):
        self.assertIsInstance(result, SearchResult)
        self.assertEqual(result.status, SOLVED)
        self.assertIsInstance(result.solution, list)
        self.assertTrue(student.is_solved(cube.apply_moves(start, result.solution)),
                        "解を開始状態に適用しても完成状態になりません")


# ----------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------
class TestIsSolved(unittest.TestCase):

    def test_solved(self):
        self.assertIs(student.is_solved(cube.solved_state()), True)
        self.assertIs(student.is_solved(cube.solved_state(2)), True)

    def test_one_move_is_not_solved(self):
        for move in cube.ALL_MOVES:
            with self.subTest(move=move):
                self.assertIs(student.is_solved(scrambled(move)), False)

    def test_list_input_not_changed(self):
        state = list(scrambled("R U"))
        copy = list(state)
        self.assertIs(student.is_solved(state), False)
        self.assertEqual(state, copy)

    def test_only_one_sticker_differs(self):
        state = list(cube.solved_state())
        state[cube.sticker_index("D", 2, 2)] = "W"
        self.assertIs(student.is_solved(tuple(state)), False)


class TestStateKey(unittest.TestCase):

    def test_hashable_and_equal(self):
        a = student.state_key(scrambled("R R"))
        b = student.state_key(scrambled("R2"))
        hash(a)
        self.assertEqual(a, b)
        self.assertEqual(len({a, b}), 1)

    def test_different_states(self):
        keys = {student.state_key(scrambled(m)) for m in cube.ALL_MOVES}
        self.assertEqual(len(keys), 18)
        self.assertNotEqual(student.state_key(scrambled("R")), student.state_key(scrambled("R'")))

    def test_list_and_tuple(self):
        state = scrambled("R U F")
        as_list = list(state)
        self.assertEqual(student.state_key(as_list), student.state_key(state))
        hash(student.state_key(as_list))
        self.assertEqual(as_list, list(state))

    def test_count_distinct_states(self):
        """異なる操作列が同じ状態になることを、set で確かめる"""
        sequences = ["R R", "R2", "R L", "L R", "", "R U R' U' " * 6, "U"]
        keys = {student.state_key(scrambled(s)) for s in sequences}
        self.assertEqual(len(keys), 4)


class TestSuccessors(unittest.TestCase):

    def test_all_moves(self):
        start = scrambled("R U")
        result = student.successors(start, cube.ALL_MOVES)
        self.assertEqual(len(result), 18)
        self.assertEqual([m for m, _ in result], list(cube.ALL_MOVES))
        for move, child in result:
            with self.subTest(move=move):
                self.assertEqual(tuple(child), cube.apply_move(start, move))

    def test_subset_and_order(self):
        result = student.successors(cube.solved_state(), ["U", "R"])
        self.assertEqual([m for m, _ in result], ["U", "R"])
        self.assertEqual(student.successors(cube.solved_state(), []), [])

    def test_input_not_changed(self):
        state = list(scrambled("F"))
        copy = list(state)
        student.successors(state, cube.ALL_MOVES)
        self.assertEqual(state, copy)


class TestReconstructPath(unittest.TestCase):

    def test_example(self):
        parent = {"S": None, "A": ("S", "R"), "B": ("A", "U"), "C": ("S", "F")}
        copy = dict(parent)
        self.assertEqual(student.reconstruct_path(parent, "B"), ["R", "U"])
        self.assertEqual(student.reconstruct_path(parent, "C"), ["F"])
        self.assertEqual(student.reconstruct_path(parent, "S"), [])
        self.assertEqual(parent, copy)

    def test_long_path(self):
        parent = {0: None}
        for k in range(1, 30):
            parent[k] = (k - 1, cube.ALL_MOVES[k % 18])
        self.assertEqual(student.reconstruct_path(parent, 29), [cube.ALL_MOVES[k % 18] for k in range(1, 30)])


class TestBFS(SearchTestBase):

    def test_solved_start(self):
        result = student.bfs(cube.solved_state())
        self.assertEqual((result.status, result.solution, result.expanded, result.visited), (SOLVED, [], 0, 1))
        self.assertEqual(result.algorithm, "BFS")

    def test_one_move(self):
        for move in cube.ALL_MOVES:
            with self.subTest(move=move):
                start = scrambled(move)
                result = student.bfs(start)
                self.assert_valid_solution(start, result)
                self.assertEqual(result.solution, [cube.inverse_move(move)])

    def test_shortest_on_cases(self):
        """data/scramble_cases.json の最短手数（教員が確かめた値）と一致する"""
        for case_id in ["two_R_U", "two_same_face", "inverse_cancel", "opposite_faces",
                        "three_R_U_Fp", "three_F_R2_Up", "2x2_three", "2x2_four_sexy"]:
            case = CASES[case_id]
            with self.subTest(case=case_id):
                start = benchmark.case_state(case)
                result = student.bfs(start, max_depth=4)
                self.assert_valid_solution(start, result)
                self.assertEqual(len(result.solution), case["optimal_htm"])

    def test_scramble_length_is_not_shortest(self):
        self.assertEqual(student.bfs(scrambled("R R")).solution, ["R2"])
        self.assertEqual(student.bfs(scrambled("R U U'")).solution, ["R'"])

    def test_depth_limit_and_counts(self):
        """3 手の問題を深さ 2 までで探す：解はない。数え方の仕様どおりの数になる"""
        start = scrambled("R U F'")
        result = student.bfs(start, max_depth=2)
        self.assertEqual(result.status, DEPTH_LIMIT)
        self.assertIsNone(result.solution)
        self.assertEqual(result.expanded, 1 + 18)          # 深さ 0 と 1 の状態だけを展開する
        self.assertEqual(result.generated, 19 * 18)
        self.assertEqual(result.visited, 1 + 18 + 243)     # 深さ 2 までの異なる状態の数
        self.assertEqual(result.duplicates, result.generated - (result.visited - 1))

    def test_fifo_order(self):
        """BFS は浅い状態から順に展開する（キューの先頭から取り出す）"""
        result = student.bfs(scrambled("R U F'"), max_depth=3)
        depths = result.expanded_depths
        self.assertGreater(len(depths), 20)
        self.assertEqual(depths, sorted(depths))
        self.assertEqual(depths[:19], [0] + [1] * 18)

    def test_node_limit(self):
        result = student.bfs(benchmark.case_state(CASES["five_mixed"]), max_depth=5, max_nodes=1000)
        self.assertEqual(result.status, NODE_LIMIT)
        self.assertIsNone(result.solution)
        self.assertLessEqual(result.generated, 1000 + 18)
        self.assertGreaterEqual(result.generated, 1000)

    def test_time_limit(self):
        result = student.bfs(benchmark.case_state(CASES["six_mixed"]), max_depth=6, max_nodes=3_000_000,
                            timeout_seconds=0.05)
        self.assertEqual(result.status, TIME_LIMIT)
        self.assertLess(result.elapsed, 2.0)

    def test_not_found_with_small_move_set(self):
        """U の操作だけでは R で崩した状態は戻せない。到達できる 4 状態を調べ尽くして NOT_FOUND"""
        result = student.bfs(scrambled("R"), moves=["U", "U'", "U2"], max_depth=10)
        self.assertEqual(result.status, NOT_FOUND)
        self.assertEqual(result.visited, 4)

    def test_two_by_two_default_moves(self):
        start = scrambled("R U F'", 2)
        result = student.bfs(start)
        self.assert_valid_solution(start, result)
        self.assertTrue(set(result.solution) <= set(cube.MOVE_SETS["2x2x2-HTM"]))

    def test_start_not_changed_and_invalid_limits(self):
        start = list(scrambled("R U"))
        copy = list(start)
        student.bfs(start)
        self.assertEqual(start, copy)
        for kwargs in ({"max_depth": -1}, {"max_nodes": 0}, {"timeout_seconds": 0}):
            with self.subTest(**kwargs), self.assertRaises(ValueError):
                student.bfs(scrambled("R"), **kwargs)
        with self.assertRaises(ValueError):
            student.bfs(scrambled("R"), moves=["R", "X"])


# ----------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------
class TestDepthLimitedDFS(SearchTestBase):

    def test_solved_start(self):
        result = student.depth_limited_dfs(cube.solved_state())
        self.assertEqual((result.status, result.solution, result.visited), (SOLVED, [], 1))
        self.assertEqual(result.algorithm, "DFS")

    def test_finds_valid_solution_within_limit(self):
        for case_id in ["one_R", "two_R_U", "three_R_U_Fp", "four_sexy", "2x2_three"]:
            case = CASES[case_id]
            with self.subTest(case=case_id):
                start = benchmark.case_state(case)
                result = student.depth_limited_dfs(start, max_depth=case["optimal_htm"])
                self.assert_valid_solution(start, result)
                self.assertLessEqual(len(result.solution), case["optimal_htm"])

    def test_solution_within_larger_limit(self):
        start = scrambled("R U")
        result = student.depth_limited_dfs(start, max_depth=3)
        self.assert_valid_solution(start, result)
        self.assertLessEqual(len(result.solution), 3)

    def test_lifo_order(self):
        """DFS は 1 つの経路を深く進む（スタックの最後から取り出す）"""
        result = student.depth_limited_dfs(scrambled("R U F'"), max_depth=2)
        self.assertEqual(result.status, DEPTH_LIMIT)
        self.assertEqual(result.expanded_depths[:3], [0, 1, 1])
        result = student.depth_limited_dfs(scrambled("R U F' D"), max_depth=3)
        self.assertEqual(result.expanded_depths[:3], [0, 1, 2])
        self.assertLessEqual(result.max_frontier, 3 * 18)

    def test_depth_limit(self):
        result = student.depth_limited_dfs(scrambled("R U F'"), max_depth=2)
        self.assertEqual(result.status, DEPTH_LIMIT)
        self.assertIsNone(result.solution)
        self.assertEqual(result.visited, 1 + 18 + 243)

    def test_revisit_from_shallower_path(self):
        """深い経路で先に見つけた状態に、浅い経路からもう一度来たときは調べ直す（解を見落とさない）"""
        for case_id in ["three_opposite_pair", "three_R_U_Fp", "three_F_R2_Up", "four_mixed", "four_sexy"]:
            case = CASES[case_id]
            for moves in (cube.ALL_MOVES, tuple(reversed(cube.ALL_MOVES))):
                with self.subTest(case=case_id, reversed=moves[0] != "U"):
                    start = benchmark.case_state(case)
                    result = student.depth_limited_dfs(start, moves, max_depth=case["optimal_htm"])
                    self.assert_valid_solution(start, result)
        for scramble in ["F R' L'", "F2 R2 L2", "L F2 B'"]:
            for moves in (cube.ALL_MOVES, tuple(reversed(cube.ALL_MOVES))):
                with self.subTest(scramble=scramble, reversed=moves[0] != "U"):
                    start = scrambled(scramble)
                    self.assert_valid_solution(start, student.depth_limited_dfs(start, moves, max_depth=3))

    def test_limits_and_not_found(self):
        result = student.depth_limited_dfs(scrambled("R U F' D2 L"), max_depth=5, max_nodes=500)
        self.assertEqual(result.status, NODE_LIMIT)
        result = student.depth_limited_dfs(scrambled("R"), moves=["U", "U'", "U2"], max_depth=10)
        self.assertEqual(result.status, NOT_FOUND)
        with self.assertRaises(ValueError):
            student.depth_limited_dfs(scrambled("R"), max_depth=-1)


class TestBidirectionalBFS(SearchTestBase):
    """B1-L2-2（選択課題）。取り組まない場合は、すべて「未実装」でスキップされる。"""

    def test_same_length_as_bfs(self):
        for case_id in ["one_U2", "two_R_U", "two_same_face", "opposite_faces", "three_R_U_Fp",
                        "four_sexy", "four_mixed", "five_mixed", "2x2_four_sexy", "2x2_bibfs_layer",
                        "2x2_random6_seed2026"]:
            case = CASES[case_id]
            with self.subTest(case=case_id):
                start = benchmark.case_state(case)
                result = student.bidirectional_bfs(start)
                self.assert_valid_solution(start, result)
                self.assertEqual(len(result.solution), case["optimal_htm"])
                self.assertEqual(result.algorithm, "BiBFS")

    def test_solved_and_limits(self):
        self.assertEqual(student.bidirectional_bfs(cube.solved_state()).solution, [])
        self.assertEqual(student.bidirectional_bfs(scrambled("R U F'"), max_depth=2).status, DEPTH_LIMIT)
        self.assertEqual(student.bidirectional_bfs(scrambled("R U F' D2 L B'"), max_nodes=100).status, NODE_LIMIT)

    def test_moves_without_inverse(self):
        with self.assertRaises(ValueError):
            student.bidirectional_bfs(scrambled("R"), moves=["R", "U"])


class TestCountStatesByDepth(unittest.TestCase):

    def test_three_by_three(self):
        self.assertEqual(student.count_states_by_depth(cube.solved_state(), max_depth=3), [1, 18, 243, 3240])

    def test_two_by_two(self):
        self.assertEqual(student.count_states_by_depth(cube.solved_state(2), max_depth=4), [1, 9, 54, 321, 1847])

    def test_from_scrambled_start(self):
        """どの状態から数えても、深さごとの状態数は同じになる"""
        self.assertEqual(student.count_states_by_depth(scrambled("R U F' D"), max_depth=2), [1, 18, 243])

    def test_small_move_set_and_limit(self):
        self.assertEqual(student.count_states_by_depth(cube.solved_state(), ["U", "U'", "U2"], max_depth=3),
                         [1, 3, 0, 0])
        self.assertEqual(student.count_states_by_depth(cube.solved_state(), max_depth=3, max_nodes=100), [1, 18])
        self.assertEqual(student.count_states_by_depth(cube.solved_state(), max_depth=0), [1])


if __name__ == "__main__":
    unittest.main()
