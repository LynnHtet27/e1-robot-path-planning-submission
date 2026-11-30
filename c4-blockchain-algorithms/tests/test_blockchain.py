"""C-4：Level 1（ハッシュ計算・ブロック・チェーンの検証・改ざん）のテスト

Notebook の学生実装課題の関数をテストする（Notebook を保存してから実行）。
実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_blockchain -v
期待値は、hashlib で別に計算した値と、壊し方から決めた Tiny データの結果（data/tiny/expected_results.json）。
"""

import copy
import unittest

import bcdata
from tests.notebook_tasks import student

EXPECTED = bcdata.load_json("expected_results")
VALID = bcdata.load_json("chain_valid")
TXS = bcdata.load_json("transactions_tiny")
L1_CHAINS = ["chain_valid", "chain_tampered_amount", "chain_tampered_rehash_one", "chain_tampered_rehash_all",
             "chain_bad_previous_hash", "chain_bad_index", "chain_missing_field", "chain_wrong_type", "chain_bad_genesis",
             "chain_deleted_block", "chain_swapped_blocks", "chain_pow_d2", "chain_pow_bad_nonce", "chain_pow_low_difficulty"]


class TestBlockHash(unittest.TestCase):

    def test_genesis_value(self):
        block = {"index": 0, "timestamp": "2026-04-01T00:00:00Z", "transactions": [],
                 "previous_hash": "0" * 64, "nonce": 0, "difficulty": 0}
        self.assertEqual(student.calculate_block_hash(block), EXPECTED["genesis_hash"])

    def test_excludes_hash_and_key_order(self):
        block = copy.deepcopy(VALID[2])
        stored = block["hash"]
        self.assertEqual(student.calculate_block_hash(block), stored)
        block["hash"] = "f" * 64
        self.assertEqual(student.calculate_block_hash(block), stored)
        reordered = {k: block[k] for k in reversed(list(block))}
        self.assertEqual(student.calculate_block_hash(reordered), stored)

    def test_sensitive_and_not_mutating(self):
        block = copy.deepcopy(VALID[1])
        before = copy.deepcopy(block)
        h = student.calculate_block_hash(block)
        self.assertEqual(block, before)
        for field, value in [("index", 9), ("timestamp", "x"), ("previous_hash", "1" * 64), ("nonce", 1), ("difficulty", 1)]:
            with self.subTest(field=field):
                self.assertNotEqual(student.calculate_block_hash(dict(block, **{field: value})), h)
        changed = copy.deepcopy(block)
        changed["transactions"][0]["amount"] += 1
        self.assertNotEqual(student.calculate_block_hash(changed), h)

    def test_missing_field(self):
        block = copy.deepcopy(VALID[1])
        del block["nonce"]
        with self.assertRaises(ValueError):
            student.calculate_block_hash(block)


class TestCreate(unittest.TestCase):

    def test_genesis(self):
        self.assertEqual(student.create_genesis_block(), VALID[0])

    def test_create_block_matches_tiny(self):
        chain = [VALID[0]]
        for i in range(1, 5):
            block = student.create_block(chain[-1], TXS[3 * (i - 1):3 * i], bcdata.block_timestamp(i))
            self.assertEqual(block, VALID[i])
            chain.append(block)

    def test_copy_and_errors(self):
        txs = copy.deepcopy(TXS[:2])
        prev = copy.deepcopy(VALID[0])
        block = student.create_block(prev, txs, "t")
        txs[0]["amount"] = 999
        txs.append({"tx_id": "X"})
        self.assertEqual(len(block["transactions"]), 2)
        self.assertNotEqual(block["transactions"][0]["amount"], 999)
        self.assertEqual(prev, VALID[0])
        self.assertEqual((block["index"], block["nonce"], block["difficulty"]), (1, 0, 0))
        for args in [(VALID[0], "T1", "t"), (VALID[0], [], 123)]:
            with self.subTest(args=args[1:]), self.assertRaises(ValueError):
                student.create_block(*args)


class TestAppend(unittest.TestCase):

    def test_append(self):
        chain = VALID[:2]
        result = student.append_block(chain, VALID[2])
        self.assertEqual(result, VALID[:3])
        self.assertEqual(len(chain), 2)
        self.assertIsNot(result, chain)

    def test_errors(self):
        bad_hash = dict(VALID[2], hash="0" * 64)
        for chain, block in [([], VALID[0]), (VALID[:2], VALID[3]), (VALID[:2], dict(VALID[2], index=7)), (VALID[:2], bad_hash)]:
            with self.subTest(index=block.get("index")), self.assertRaises(ValueError):
                student.append_block(chain, block)


class TestValidate(unittest.TestCase):

    def test_validate_block(self):
        for block in VALID:
            self.assertIs(student.validate_block(block), True)
        self.assertIs(student.validate_block(bcdata.load_json("chain_tampered_amount")[2]), False)
        self.assertIs(student.validate_block(bcdata.load_json("chain_missing_field")[1]), False)
        self.assertIs(student.validate_block(bcdata.load_json("chain_wrong_type")[1]), False)
        for bad in [dict(VALID[1], index=True), dict(VALID[1], nonce=-1), dict(VALID[1], difficulty=65),
                    dict(VALID[1], previous_hash="abc"), dict(VALID[1], transactions="x"), "block", None]:
            with self.subTest(bad=str(bad)[:30]):
                self.assertIs(student.validate_block(bad), False)

    def test_validate_chain_tiny(self):
        for name in L1_CHAINS:
            with self.subTest(chain=name):
                self.assertIs(student.validate_chain(bcdata.load_json(name)), EXPECTED[name]["validate_chain"])

    def test_validate_chain_edges(self):
        self.assertIs(student.validate_chain([]), False)
        self.assertIs(student.validate_chain([VALID[0]]), True)
        self.assertIs(student.validate_chain(VALID[1:]), False)          # Genesis がない
        self.assertIs(student.validate_chain(VALID[:-1]), True)          # 最後を削除しても内部の検証は通る（限界）
        last_changed = copy.deepcopy(VALID)
        last_changed[-1]["transactions"][0]["amount"] = 1                 # 最後のブロックだけ変える
        self.assertIs(student.validate_chain(last_changed), False)
        first_changed = copy.deepcopy(VALID)
        first_changed[1]["transactions"][0]["amount"] = 1
        self.assertIs(student.validate_chain(first_changed), False)

    def test_find_invalid_blocks(self):
        for name in L1_CHAINS:
            with self.subTest(chain=name):
                self.assertEqual(student.find_invalid_blocks(bcdata.load_json(name)), EXPECTED[name]["find_invalid_blocks"])
        self.assertEqual(student.find_invalid_blocks([]), [])
        chain = copy.deepcopy(VALID)
        before = copy.deepcopy(chain)
        student.find_invalid_blocks(chain)
        student.validate_chain(chain)
        self.assertEqual(chain, before)


class TestRehash(unittest.TestCase):

    def test_rehash_from(self):
        tampered = bcdata.load_json("chain_tampered_amount")
        before = copy.deepcopy(tampered)
        self.assertEqual(student.rehash_from(tampered, 2), bcdata.load_json("chain_tampered_rehash_all"))
        self.assertEqual(tampered, before)
        self.assertEqual(student.find_invalid_blocks(student.rehash_from(tampered, 4)), [2])
        self.assertEqual(student.rehash_from(VALID, 0), VALID)
        for position in (-1, 5, "2"):
            with self.subTest(position=position), self.assertRaises(ValueError):
                student.rehash_from(VALID, position)


class TestFindTransaction(unittest.TestCase):
    """C4-L1-9（選択）"""

    def test_find_transaction(self):
        self.assertEqual(student.find_transaction(VALID, "T00004"), (2, TXS[3]))
        self.assertEqual(student.find_transaction(VALID, "T00012"), (4, TXS[11]))
        self.assertIsNone(student.find_transaction(VALID, "T99999"))
        found = student.find_transaction(VALID, "T00001")
        found[1]["amount"] = 0
        self.assertEqual(VALID[1]["transactions"][0], TXS[0])


if __name__ == "__main__":
    unittest.main()
