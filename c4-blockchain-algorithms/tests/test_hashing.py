"""C-4：教員提供の共通処理（bcdata のシリアライズ・ハッシュ・Merkle の葉と親・合成データ）のテスト

学生の関数を使わないので、何も実装していなくても成功する。
実行（c4-blockchain-algorithms ディレクトリで）:  python -m unittest tests.test_hashing -v
"""

import hashlib
import math
import unittest

import bcdata


class TestSha256(unittest.TestCase):

    def test_known_vectors(self):
        """SHA-256 の公表されているテストベクトル（FIPS 180 の例）"""
        self.assertEqual(bcdata.sha256_hex(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")
        self.assertEqual(bcdata.sha256_hex("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_deterministic_and_sensitive(self):
        self.assertEqual(bcdata.sha256_hex("ブロック"), bcdata.sha256_hex("ブロック"))
        self.assertNotEqual(bcdata.sha256_hex("abc"), bcdata.sha256_hex("abd"))
        self.assertEqual(bcdata.sha256_hex("ブロック"), hashlib.sha256("ブロック".encode("utf-8")).hexdigest())
        with self.assertRaises(TypeError):
            bcdata.sha256_hex(b"abc")

    def test_is_hash_string(self):
        self.assertTrue(bcdata.is_hash_string("0" * 64))
        for bad in ["0" * 63, "A" * 64, "g" * 64, 123, None]:
            with self.subTest(bad=bad):
                self.assertFalse(bcdata.is_hash_string(bad))


class TestCanonicalJson(unittest.TestCase):

    def test_key_order_and_spaces(self):
        self.assertEqual(bcdata.canonical_json({"b": 1, "a": [1, 2]}), '{"a":[1,2],"b":1}')
        self.assertEqual(bcdata.canonical_json({"b": 1, "a": 2}), bcdata.canonical_json({"a": 2, "b": 1}))

    def test_japanese_numbers_empty(self):
        self.assertEqual(bcdata.canonical_json({"name": "ブロック"}), '{"name":"ブロック"}')
        self.assertNotEqual(bcdata.canonical_json({"amount": 30}), bcdata.canonical_json({"amount": 30.0}))
        self.assertEqual(bcdata.canonical_json({}), "{}")
        self.assertEqual(bcdata.canonical_json([]), "[]")
        with self.assertRaises(ValueError):
            bcdata.canonical_json({"x": math.nan})


class TestMerkleHelpers(unittest.TestCase):

    def test_leaf_and_parent(self):
        leaf = hashlib.sha256(b"\x00" + b'"a"').hexdigest()
        self.assertEqual(bcdata.merkle_leaf_hash("a"), leaf)
        other = bcdata.merkle_leaf_hash("b")
        expected = hashlib.sha256(b"\x01" + bytes.fromhex(leaf) + bytes.fromhex(other)).hexdigest()
        self.assertEqual(bcdata.merkle_parent_hash(leaf, other), expected)
        self.assertNotEqual(bcdata.merkle_parent_hash(leaf, other), bcdata.merkle_parent_hash(other, leaf))
        self.assertNotEqual(bcdata.merkle_leaf_hash("a"), bcdata.sha256_hex('"a"'))      # 接頭辞で区別
        with self.assertRaises(ValueError):
            bcdata.merkle_parent_hash("xyz", other)


class TestSyntheticData(unittest.TestCase):

    def test_transactions(self):
        txs = bcdata.generate_transactions(50, seed=7)
        self.assertEqual(txs, bcdata.generate_transactions(50, seed=7))
        self.assertNotEqual(txs, bcdata.generate_transactions(50, seed=8))
        self.assertEqual(len({t["tx_id"] for t in txs}), 50)
        for t in txs:
            self.assertEqual(tuple(t), bcdata.TX_FIELDS)
            self.assertIsInstance(t["amount"], int)
            self.assertTrue(1 <= t["amount"] <= 100)
            self.assertNotEqual(t["sender"], t["receiver"])
        self.assertEqual(bcdata.generate_transactions(1, seed=1, start_id=42)[0]["tx_id"], "T00042")
        with self.assertRaises(ValueError):
            bcdata.generate_transactions(-1, seed=1)

    def test_split_and_timestamp(self):
        self.assertEqual(bcdata.split_into_blocks([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])
        self.assertEqual(bcdata.split_into_blocks([], 3), [])
        with self.assertRaises(ValueError):
            bcdata.split_into_blocks([1], 0)
        self.assertEqual(bcdata.block_timestamp(1), "2026-04-01T01:00:00Z")
        self.assertEqual(bcdata.block_timestamp(25), "2026-04-02T01:00:00Z")

    def test_constants(self):
        self.assertEqual(bcdata.HASH_FIELDS, tuple(f for f in bcdata.BLOCK_FIELDS if f != "hash"))
        self.assertEqual(bcdata.ZERO_HASH, "0" * 64)
        self.assertEqual(bcdata.short("a" * 64, 4), "aaaa…")


if __name__ == "__main__":
    unittest.main()
