"""C-4：Merkle Root（Level 2・必須）と Merkle Proof など（Level 3・選択）のテスト

実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_merkle -v
期待値は hashlib で直接計算した値。
"""

import hashlib
import unittest

from tests.notebook_tasks import student


def leaf(s):
    return hashlib.sha256(b"\x00" + ('"' + s + '"').encode("utf-8")).digest()


def parent(a, b):
    return hashlib.sha256(b"\x01" + a + b).digest()


A, B, C, D = (leaf(x) for x in "abcd")
ROOT4 = parent(parent(A, B), parent(C, D)).hex()


class TestMerkleRoot(unittest.TestCase):

    def test_values(self):
        self.assertEqual(student.merkle_root(["a"]), A.hex())
        self.assertEqual(student.merkle_root(["a", "b"]), parent(A, B).hex())
        self.assertEqual(student.merkle_root(["a", "b", "c", "d"]), ROOT4)
        self.assertNotEqual(student.merkle_root(["b", "a", "c", "d"]), ROOT4)

    def test_larger_and_errors(self):
        items = [f"x{i}" for i in range(8)]
        # 期待値は hashlib で 3 段を手で組み立てて事前に計算した値（scripts で確認）
        self.assertEqual(student.merkle_root(items), "5a03d0a43798a7aa7a09f245749b9a955b4670be6f49d7b3918159c80d507f04")
        for bad in ([], ["a", "b", "c"], ["a"] * 6):
            with self.subTest(n=len(bad)), self.assertRaises(ValueError):
                student.merkle_root(bad)


class TestMerkleProof(unittest.TestCase):
    """C4-L3-2・L3-3（選択）"""

    def test_merkle_proof(self):
        self.assertEqual(student.merkle_proof(["a", "b", "c", "d"], 2), [(D.hex(), "right"), (parent(A, B).hex(), "left")])
        self.assertEqual(student.merkle_proof(["a"], 0), [])
        items = [f"x{i}" for i in range(16)]
        root = student.merkle_root(items)
        for i in (0, 5, 15):
            proof = student.merkle_proof(items, i)
            self.assertEqual(len(proof), 4)
            self.assertIs(student.verify_merkle_proof(items[i], proof, root), True)
            self.assertIs(student.verify_merkle_proof("other", proof, root), False)
        swapped = [(h, "left" if side == "right" else "right") for h, side in student.merkle_proof(items, 5)]
        self.assertIs(student.verify_merkle_proof(items[5], swapped, root), False)
        with self.assertRaises(ValueError):
            student.merkle_proof(["a", "b"], 2)


class TestMerkleRootAny(unittest.TestCase):
    """C4-L3-4（選択）"""

    def test_merkle_root_any(self):
        self.assertEqual(student.merkle_root_any(["a", "b", "c", "d"]), ROOT4)
        self.assertEqual(student.merkle_root_any(["a", "b", "c"]), parent(parent(A, B), parent(C, C)).hex())
        self.assertEqual(student.merkle_root_any(["a", "b", "c"]), student.merkle_root_any(["a", "b", "c", "c"]))
        self.assertEqual(student.merkle_root_any(["a"]), A.hex())
        with self.assertRaises(ValueError):
            student.merkle_root_any([])


if __name__ == "__main__":
    unittest.main()
