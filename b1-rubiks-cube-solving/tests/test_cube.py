"""B-1：キューブのモデル（cube.py）と表示（visualization.py）のテスト【教員提供】

実行（b1-rubiks-cube-solving ディレクトリで）:  python -m unittest tests.test_cube -v
"""

import contextlib
import io
import random
import unittest
from collections import Counter

import cube
import visualization

# 完成状態から 1 回だけ回したときの各面の色（面の名前の文字で表す）。
# 標準的な表記法の定義（その面を正面から見て時計回り）から、コードとは別に手で求めた値。
#   並び: U R F D L B の各 9 枚（展開図の読む順）
KNOWN_ONE_MOVE = {
    "U": "UUUUUUUUU BBBRRRRRR RRRFFFFFF DDDDDDDDD FFFLLLLLL LLLBBBBBB",
    "R": "UUFUUFUUF RRRRRRRRR FFDFFDFFD DDBDDBDDB LLLLLLLLL UBBUBBUBB",
    "F": "UUUUUULLL URRURRURR FFFFFFFFF RRRDDDDDD LLDLLDLLD BBBBBBBBB",
    "D": "UUUUUUUUU RRRRRRFFF FFFFFFLLL DDDDDDDDD LLLLLLBBB BBBBBBRRR",
    "L": "BUUBUUBUU RRRRRRRRR UFFUFFUFF FDDFDDFDD LLLLLLLLL BBDBBDBBD",
    "B": "RRRUUUUUU RRDRRDRRD FFFFFFFFF DDDDDDLLL ULLULLULL BBBBBBBBB",
}
COLOR_TO_FACE = {color: face for face, color in cube.FACE_COLORS.items()}

# 名札（"U1" など）を付けた状態で、各面を 1 回回したときに、ステッカーがどこへ移るか（手で求めた値）。
#   (面, 行, 列) にある名札 → 回した後の (面, 行, 列)
KNOWN_STICKER_MOVES = {
    "R": [("F", 0, 2, "U", 0, 2), ("F", 2, 2, "U", 2, 2), ("U", 2, 2, "B", 0, 0), ("U", 0, 2, "B", 2, 0),
          ("B", 0, 0, "D", 2, 2), ("D", 0, 2, "F", 0, 2), ("R", 0, 0, "R", 0, 2), ("R", 1, 1, "R", 1, 1)],
    "U": [("F", 0, 0, "L", 0, 0), ("R", 0, 0, "F", 0, 0), ("B", 0, 2, "R", 0, 2), ("L", 0, 1, "B", 0, 1),
          ("U", 0, 0, "U", 0, 2), ("U", 2, 2, "U", 2, 0), ("F", 1, 0, "F", 1, 0)],
    "F": [("U", 2, 0, "R", 0, 0), ("U", 2, 2, "R", 2, 0), ("R", 0, 0, "D", 0, 2), ("D", 0, 0, "L", 0, 2),
          ("L", 2, 2, "U", 2, 0), ("F", 0, 0, "F", 0, 2)],
    "D": [("F", 2, 0, "R", 2, 0), ("R", 2, 2, "B", 2, 2), ("B", 2, 1, "L", 2, 1), ("L", 2, 0, "F", 2, 0),
          ("D", 0, 0, "D", 0, 2)],
    "L": [("U", 0, 0, "F", 0, 0), ("F", 2, 0, "D", 2, 0), ("D", 0, 0, "B", 2, 2), ("B", 0, 2, "U", 2, 0),
          ("L", 0, 0, "L", 0, 2)],
    "B": [("U", 0, 0, "L", 2, 0), ("L", 0, 0, "D", 2, 0), ("D", 2, 0, "R", 2, 2), ("D", 2, 2, "R", 0, 2), ("R", 0, 2, "U", 0, 0),
          ("B", 0, 0, "B", 0, 2)],
}


def as_faces(state):
    """色の状態を、面の名前の文字列（9 文字ずつ空白で区切る）にする"""
    text = "".join(COLOR_TO_FACE[c] for c in state)
    return " ".join(text[i:i + 9] for i in range(0, len(text), 9))


class TestSolvedState(unittest.TestCase):

    def test_size_3(self):
        state = cube.solved_state()
        self.assertIsInstance(state, tuple)
        self.assertEqual(len(state), 54)
        self.assertEqual(Counter(state), Counter({c: 9 for c in "WRGYOB"}))
        self.assertEqual(as_faces(state), "UUUUUUUUU RRRRRRRRR FFFFFFFFF DDDDDDDDD LLLLLLLLL BBBBBBBBB")

    def test_size_2_and_4(self):
        self.assertEqual(len(cube.solved_state(2)), 24)
        self.assertEqual(len(cube.solved_state(4)), 96)
        self.assertEqual(cube.cube_size(cube.solved_state(2)), 2)

    def test_invalid_size(self):
        for n in (0, 1, 2.5, "3"):
            with self.subTest(n=n), self.assertRaises(ValueError):
                cube.solved_state(n)
        with self.assertRaises(ValueError):
            cube.cube_size(("W",) * 50)

    def test_face_helpers(self):
        state = cube.solved_state()
        self.assertEqual(cube.face_stickers(state, "F"), ["G"] * 9)
        self.assertEqual(cube.face_rows(state, "U"), [["W"] * 3] * 3)
        self.assertEqual(cube.sticker_index("F", 0, 2), 20)
        with self.assertRaises(ValueError):
            cube.face_stickers(state, "X")


class TestKnownMoves(unittest.TestCase):
    """回転の向きと、面と面のつながりを、手で求めた値で確かめる（色の数や逆操作のテストでは見つからない誤りを見つける）"""

    def test_each_face_from_solved(self):
        for move, expected in KNOWN_ONE_MOVE.items():
            with self.subTest(move=move):
                self.assertEqual(as_faces(cube.apply_move(cube.solved_state(), move)), expected)

    def test_sticker_destinations(self):
        labeled = cube.labeled_state()
        for move, items in KNOWN_STICKER_MOVES.items():
            after = cube.apply_move(labeled, move)
            for f0, r0, c0, f1, r1, c1 in items:
                with self.subTest(move=move, sticker=f"{f0}{r0}{c0}"):
                    self.assertEqual(after[cube.sticker_index(f1, r1, c1)], labeled[cube.sticker_index(f0, r0, c0)])

    def test_prime_and_double_from_solved(self):
        """U' は U を 3 回、U2 は U を 2 回"""
        for face in cube.MOVE_FACES:
            with self.subTest(face=face):
                solved = cube.solved_state()
                self.assertEqual(cube.apply_move(solved, face + "'"), cube.apply_moves(solved, [face] * 3))
                self.assertEqual(cube.apply_move(solved, face + "2"), cube.apply_moves(solved, [face] * 2))


class TestMoveProperties(unittest.TestCase):

    def setUp(self):
        rng = random.Random(1)
        self.start = cube.apply_moves(cube.labeled_state(), [rng.choice(cube.ALL_MOVES) for _ in range(15)])

    def test_eighteen_moves_are_different(self):
        results = {cube.apply_move(cube.solved_state(), m) for m in cube.ALL_MOVES}
        self.assertEqual(len(results), 18)
        self.assertNotIn(cube.solved_state(), results)

    def test_move_is_a_permutation(self):
        """どの操作でも、ステッカー（名札）が消えたり増えたりしない"""
        for move in cube.ALL_MOVES:
            with self.subTest(move=move):
                self.assertEqual(sorted(cube.apply_move(self.start, move)), sorted(self.start))

    def test_centers_do_not_move(self):
        labeled = cube.labeled_state()
        for move in cube.ALL_MOVES:
            after = cube.apply_move(labeled, move)
            for face in cube.FACES:
                with self.subTest(move=move, face=face):
                    k = cube.sticker_index(face, 1, 1)
                    self.assertEqual(after[k], labeled[k])

    def test_move_then_inverse(self):
        for move in cube.ALL_MOVES:
            with self.subTest(move=move):
                self.assertEqual(cube.apply_move(cube.apply_move(self.start, move), cube.inverse_move(move)), self.start)

    def test_four_quarter_turns(self):
        for face in cube.MOVE_FACES:
            with self.subTest(face=face):
                state = self.start
                for k in range(1, 5):
                    state = cube.apply_move(state, face)
                    if k < 4:
                        self.assertNotEqual(state, self.start)
                self.assertEqual(state, self.start)

    def test_double_is_two_quarters(self):
        for face in cube.MOVE_FACES:
            with self.subTest(face=face):
                self.assertEqual(cube.apply_move(self.start, face + "2"), cube.apply_moves(self.start, [face, face]))

    def test_sequence_and_inverse_sequence(self):
        rng = random.Random(2)
        for _ in range(20):
            moves = [rng.choice(cube.ALL_MOVES) for _ in range(10)]
            state = cube.apply_moves(self.start, moves)
            self.assertEqual(cube.apply_moves(state, cube.inverse_moves(moves)), self.start)

    def test_inverse_names(self):
        self.assertEqual(cube.inverse_move("R"), "R'")
        self.assertEqual(cube.inverse_move("R'"), "R")
        self.assertEqual(cube.inverse_move("R2"), "R2")
        self.assertEqual(cube.inverse_moves("R U F'"), ["F", "U'", "R'"])

    def test_opposite_faces_commute(self):
        for a, b in [("R", "L"), ("U", "D'"), ("F2", "B")]:
            with self.subTest(a=a, b=b):
                self.assertEqual(cube.apply_moves(self.start, [a, b]), cube.apply_moves(self.start, [b, a]))

    def test_sexy_move_order_6(self):
        state = cube.apply_moves(self.start, " ".join(["R U R' U'"] * 6))
        self.assertEqual(state, self.start)
        self.assertNotEqual(cube.apply_moves(self.start, " ".join(["R U R' U'"] * 3)), self.start)


class TestImmutability(unittest.TestCase):

    def test_input_list_not_changed(self):
        state = list(cube.solved_state())
        copy = list(state)
        result = cube.apply_move(state, "R")
        self.assertEqual(state, copy)
        self.assertIsInstance(result, tuple)
        cube.apply_moves(state, "R U F")
        self.assertEqual(state, copy)

    def test_tuple_cannot_be_changed(self):
        state = cube.solved_state()
        with self.assertRaises(TypeError):
            state[0] = "R"     # type: ignore[index]


class TestParseAndErrors(unittest.TestCase):

    def test_parse(self):
        self.assertEqual(cube.parse_moves("R U' F2"), ["R", "U'", "F2"])
        self.assertEqual(cube.parse_moves(["R", "U2"]), ["R", "U2"])
        self.assertEqual(cube.parse_moves(""), [])
        self.assertEqual(cube.parse_moves("R’"), ["R'"])

    def test_unknown_moves(self):
        for text in ["X", "R3", "r", "RU", "M"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                cube.apply_moves(cube.solved_state(), text)
        with self.assertRaises(ValueError):
            cube.apply_move(cube.solved_state(), 5)
        with self.assertRaises(ValueError):
            cube.apply_move(("W",) * 10, "R")


class TestScramble(unittest.TestCase):

    def test_reproducible(self):
        self.assertEqual(cube.random_scramble(10, seed=5), cube.random_scramble(10, seed=5))
        self.assertNotEqual(cube.random_scramble(10, seed=5), cube.random_scramble(10, seed=6))

    def test_length_and_moves(self):
        scramble = cube.random_scramble(25, seed=1)
        self.assertEqual(len(scramble), 25)
        self.assertTrue(set(scramble) <= set(cube.ALL_MOVES))
        for a, b in zip(scramble, scramble[1:]):
            self.assertNotEqual(a[0], b[0])

    def test_2x2_scramble_uses_rfu(self):
        self.assertTrue(set(cube.random_scramble(30, seed=1, n=2)) <= set(cube.MOVE_SETS["2x2x2-HTM"]))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            cube.random_scramble(-1)
        with self.assertRaises(ValueError):
            cube.random_scramble(3, moves=["U", "U'"])

    def test_scramble_and_undo(self):
        moves = cube.random_scramble(20, seed=3)
        state = cube.scramble(moves)
        self.assertEqual(cube.apply_moves(state, cube.inverse_moves(moves)), cube.solved_state())


class TestTwoByTwo(unittest.TestCase):

    def test_rfu_keeps_dbl_corner(self):
        """2×2×2 の 9 種類の操作では、左・下・後ろのコーナーが動かない"""
        labeled = cube.labeled_state(2)
        dbl = [cube.sticker_index("D", 1, 0, 2), cube.sticker_index("L", 1, 0, 2), cube.sticker_index("B", 1, 1, 2)]
        rng = random.Random(4)
        state = cube.apply_moves(labeled, [rng.choice(cube.MOVE_SETS["2x2x2-HTM"]) for _ in range(50)])
        for k in dbl:
            self.assertEqual(state[k], labeled[k])

    def test_known_r_move(self):
        state = cube.apply_move(cube.solved_state(2), "R")
        self.assertEqual(cube.face_rows(state, "U"), [["W", "G"], ["W", "G"]])
        self.assertEqual(cube.face_rows(state, "B"), [["W", "B"], ["W", "B"]])


class TestVisualization(unittest.TestCase):

    def test_text_net(self):
        lines = visualization.net_lines(cube.solved_state())
        self.assertEqual(len(lines), 9)
        self.assertEqual(lines[3].split(), list("OOOGGGRRRBBB"))
        self.assertEqual(lines[0].split(), list("WWW"))
        self.assertGreater(len(lines[0]) - len(lines[0].lstrip()), 0)

    def test_labeled_net_and_print(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            visualization.print_cube(cube.labeled_state(), "名札")
            visualization.show_cube(cube.solved_state(2))
            visualization.legend()
            final = visualization.show_moves(cube.solved_state(), "R U")
        self.assertIn("U1", out.getvalue())
        self.assertIn("2 手目: U", out.getvalue())
        self.assertEqual(final, cube.scramble("R U"))

    def test_html(self):
        text = visualization.cube_html(cube.scramble("R"))
        self.assertEqual(text.count("border:1px"), 54)
        self.assertIn("#009b48", text)


if __name__ == "__main__":
    unittest.main()
