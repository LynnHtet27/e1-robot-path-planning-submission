"""C-4：Tiny データ（data/tiny/）のテスト（学生の関数を使わない）

実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_data -v
"""

import hashlib
import unittest

import bcdata

CHAINS = ["chain_valid", "chain_tampered_amount", "chain_tampered_rehash_one", "chain_tampered_rehash_all",
          "chain_bad_previous_hash", "chain_bad_index", "chain_missing_field", "chain_wrong_type", "chain_bad_genesis",
          "chain_deleted_block", "chain_swapped_blocks", "chain_pow_d2", "chain_pow_bad_nonce", "chain_pow_low_difficulty"]


class TestTinyData(unittest.TestCase):

    def test_files_and_expectations(self):
        names = bcdata.list_datasets()
        for name in CHAINS + ["transactions_tiny", "transactions_invalid", "checkpoint", "expected_results"]:
            self.assertIn(name, names)
        expected = bcdata.load_json("expected_results")
        for name in CHAINS:
            with self.subTest(chain=name):
                self.assertIn("validate_chain", expected[name])
                self.assertIsInstance(expected[name]["find_invalid_blocks"], list)

    def test_genesis_hash_independent(self):
        """Genesis Block の hash を、手で書いた JSON 文字列から hashlib で直接計算した値と比べる"""
        text = ('{"difficulty":0,"index":0,"nonce":0,"previous_hash":"' + "0" * 64 +
                '","timestamp":"2026-04-01T00:00:00Z","transactions":[]}')
        expected = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.assertEqual(bcdata.load_json("expected_results")["genesis_hash"], expected)
        self.assertEqual(bcdata.load_json("chain_valid")[0]["hash"], expected)

    def test_valid_chain_shape(self):
        chain = bcdata.load_json("chain_valid")
        self.assertEqual(len(chain), 5)
        for i, block in enumerate(chain):
            self.assertEqual(tuple(sorted(block)), tuple(sorted(bcdata.BLOCK_FIELDS)))
            self.assertEqual(block["index"], i)
            if i:
                self.assertEqual(block["previous_hash"], chain[i - 1]["hash"])
                self.assertEqual(len(block["transactions"]), 3)
        checkpoint = bcdata.load_json("checkpoint")
        self.assertEqual((checkpoint["length"], checkpoint["last_hash"]), (5, chain[-1]["hash"]))

    def test_pow_chain_meets_rule(self):
        for block in bcdata.load_json("chain_pow_d2")[1:]:
            self.assertEqual(block["difficulty"], 2)
            self.assertTrue(block["hash"].startswith("00"))
        low = bcdata.load_json("chain_pow_low_difficulty")
        self.assertEqual([b["difficulty"] for b in low[1:]], [2, 1, 1])

    def test_load_returns_copy(self):
        a = bcdata.load_json("chain_valid")
        a[0]["index"] = 99
        self.assertEqual(bcdata.load_json("chain_valid")[0]["index"], 0)
        with self.assertRaises(FileNotFoundError):
            bcdata.load_json("no_such_file")


if __name__ == "__main__":
    unittest.main()
