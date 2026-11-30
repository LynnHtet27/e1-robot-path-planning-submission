"""C-4：Level 2（Proof of Work）のテスト

実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_pow -v
"""

import copy
import unittest

import bcdata
from tests.notebook_tasks import student

EXPECTED = bcdata.load_json("expected_results")
VALID = bcdata.load_json("chain_valid")
POW = bcdata.load_json("chain_pow_d2")


class TestMeetsDifficulty(unittest.TestCase):

    def test_values(self):
        self.assertIs(student.meets_difficulty("f" * 64, 0), True)
        self.assertIs(student.meets_difficulty("0" * 64, 64), True)
        self.assertIs(student.meets_difficulty("00" + "a" * 62, 2), True)
        self.assertIs(student.meets_difficulty("00" + "a" * 62, 3), False)
        self.assertIs(student.meets_difficulty("0a" + "0" * 62, 2), False)    # 先頭に続いていない 0 は数えない

    def test_invalid(self):
        for args in [("0" * 64, -1), ("0" * 64, 65), ("0" * 64, True), ("0" * 64, 1.0), ("00xyz", 1), ("0" * 63, 1), (None, 0)]:
            with self.subTest(args=str(args)[:30]), self.assertRaises(ValueError):
                student.meets_difficulty(*args)


class TestMine(unittest.TestCase):

    def test_reproduce_tiny(self):
        for i in range(1, 4):
            with self.subTest(block=i):
                start = dict(copy.deepcopy(POW[i]), nonce=0, difficulty=0, hash="0" * 64)
                result = student.mine_block(start, 2, 100_000)
                self.assertTrue(result["success"])
                self.assertEqual(result["block"], POW[i])
                self.assertEqual(result["nonce"], POW[i]["nonce"])
                self.assertEqual(result["attempts"], POW[i]["nonce"] + 1)

    def test_difficulty_zero_and_counts(self):
        result = student.mine_block(VALID[1], 0, 10)
        self.assertEqual((result["success"], result["nonce"], result["attempts"]), (True, 0, 1))
        self.assertEqual(result["block"]["hash"], VALID[1]["hash"])
        self.assertGreaterEqual(result["elapsed"], 0)

    def test_limit_and_not_mutating(self):
        block = copy.deepcopy(VALID[2])
        before = copy.deepcopy(block)
        result = student.mine_block(block, 64, 30)
        self.assertEqual((result["success"], result["attempts"], result["block"], result["nonce"]), (False, 30, None, None))
        self.assertEqual(block, before)
        ok = student.mine_block(block, 1, 10_000)
        self.assertEqual(block, before)
        self.assertEqual(ok["block"]["difficulty"], 1)
        self.assertTrue(ok["block"]["hash"].startswith("0"))
        self.assertTrue(student.validate_block(ok["block"]))

    def test_invalid(self):
        for args in [(VALID[1], 1, 0), (VALID[1], 1, -5), (VALID[1], 65, 10), (VALID[1], -1, 10), (VALID[1], 1, 2.5)]:
            with self.subTest(args=args[1:]), self.assertRaises(ValueError):
                student.mine_block(*args)


class TestValidatePowChain(unittest.TestCase):

    def test_tiny(self):
        for name in ["chain_pow_d2", "chain_pow_bad_nonce", "chain_pow_low_difficulty"]:
            for rule, value in EXPECTED[name]["validate_pow_chain"].items():
                with self.subTest(chain=name, rule=rule):
                    self.assertIs(student.validate_pow_chain(bcdata.load_json(name), int(rule)), value)

    def test_level1_and_invalid(self):
        self.assertIs(student.validate_pow_chain(VALID, 0), True)            # Level 1 のチェーンは規則 0 で正しい
        self.assertIs(student.validate_pow_chain(VALID, 1), False)
        self.assertIs(student.validate_pow_chain(bcdata.load_json("chain_tampered_amount"), 0), False)
        self.assertIs(student.validate_pow_chain([POW[0]], 5), True)         # Genesis だけ（PoW の対象外）
        for rule in (-1, 65, "2"):
            with self.subTest(rule=rule), self.assertRaises(ValueError):
                student.validate_pow_chain(POW, rule)


class TestRemine(unittest.TestCase):
    """C4-L3-1（選択）"""

    def test_remine_from(self):
        changed = copy.deepcopy(POW)
        changed[2]["transactions"][0]["amount"] = 999
        result = student.remine_from(changed, 2, 2, 200_000)
        self.assertTrue(result["success"])
        self.assertIs(student.validate_pow_chain(result["chain"], 2), True)
        self.assertEqual(result["chain"][:2], POW[:2])
        self.assertGreater(result["attempts"], 1)
        fail = student.remine_from(changed, 2, 64, 5)
        self.assertEqual((fail["success"], fail["chain"], fail["attempts"]), (False, None, 5))
        with self.assertRaises(ValueError):
            student.remine_from(changed, 0, 1, 10)


if __name__ == "__main__":
    unittest.main()
