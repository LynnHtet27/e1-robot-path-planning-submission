"""C-4：ブロックと取引の仕様・共通処理・データ（【教員提供コード】このファイルは編集しなくてよい）

■ 取引（transaction）：辞書
    {"tx_id": "T0001", "sender": "alice", "receiver": "bob", "amount": 30}
    amount は「教材ポイント」の正の整数（小数・浮動小数点は使わない）。実在の通貨・暗号資産ではない。

■ ブロック（block）：辞書（BLOCK_FIELDS の 7 つのフィールド）
    index         int    チェーンの中の位置（Genesis Block は 0、次は 1, 2, ...）
    timestamp     str    "2026-04-01T09:00:00Z" の形（UTC、教材では文字列として扱い、比較・計算はしない）
    transactions  list   取引の辞書のリスト（空でもよい）
    previous_hash str    直前のブロックの hash（SHA-256 の 16 進数 64 文字）。Genesis Block は "0" × 64
    nonce         int    0 以上の整数（Proof of Work で変える数。Level 1 では 0）
    difficulty    int    0 以上の整数（Proof of Work の難易度。Level 1 では 0）
    hash          str    このブロックのハッシュ値（16 進数 64 文字の小文字）

  ハッシュ計算の対象：hash **以外**の 6 つのフィールド（HASH_FIELDS）。hash 自身は対象にしない。
  ハッシュ値 = SHA-256( canonical_json(対象の 6 フィールドだけの辞書) を UTF-8 にしたバイト列 ) の 16 進数表記

■ 決定的なシリアライズ（この教材の規則。国際標準の canonical JSON と同じものではない）
    json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
  キーを辞書順に並べ、空白を入れないので、同じ内容の辞書からは必ず同じ文字列になる。
  NaN・Infinity は使えない（エラー）。整数 30 と小数 30.0 は別の文字列になるので、金額は整数にそろえる。

■ Genesis Block（最初のブロック）
    index 0、timestamp GENESIS_TIMESTAMP、transactions []、previous_hash ZERO_HASH、nonce 0、difficulty 0
  Genesis Block は Proof of Work の対象にしない（難易度の規則は index 1 以降に適用する）。

■ データ（data/。すべて教材用の合成データ。詳しくは data/data_dictionary.md）
"""

import copy
import hashlib
import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

BLOCK_FIELDS = ("index", "timestamp", "transactions", "previous_hash", "nonce", "difficulty", "hash")
HASH_FIELDS = ("index", "timestamp", "transactions", "previous_hash", "nonce", "difficulty")
FIELD_TYPES = {"index": int, "timestamp": str, "transactions": list, "previous_hash": str,
               "nonce": int, "difficulty": int, "hash": str}
TX_FIELDS = ("tx_id", "sender", "receiver", "amount")

ZERO_HASH = "0" * 64
GENESIS_TIMESTAMP = "2026-04-01T00:00:00Z"
MAX_DIFFICULTY = 64                     # 16 進数 64 文字なので、先頭のゼロは最大 64 個
SAFE_DIFFICULTY = 4                     # 教材で自動実行してよい難易度の上限（5 以上は理論の計算か、明示的な選択実験）
HEX_DIGITS = set("0123456789abcdef")


# ----------------------------------------------------------------------
# シリアライズとハッシュ（Level 0 の説明で使う共通処理）
# ----------------------------------------------------------------------
def canonical_json(obj):
    """この教材の規則で、辞書・リストなどを決定的な JSON 文字列にする（キーは辞書順、空白なし）"""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sha256_hex(text):
    """文字列を UTF-8 のバイト列にして、SHA-256 のハッシュ値を 16 進数 64 文字で返す"""
    if not isinstance(text, str):
        raise TypeError(f"文字列を渡してください（{type(text).__name__}）")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_hash_string(value):
    """value が SHA-256 の 16 進数表記（小文字 64 文字）の形をしているか"""
    return isinstance(value, str) and len(value) == 64 and set(value) <= HEX_DIGITS


def short(hash_value, length=10):
    """表示用：ハッシュ値の先頭 length 文字（検証には必ず完全な値を使うこと）"""
    return hash_value[:length] + "…" if isinstance(hash_value, str) and len(hash_value) > length else str(hash_value)


# ----------------------------------------------------------------------
# Merkle Tree の 1 つの葉・1 つの親のハッシュ（RFC 6962 と同じ接頭辞 0x00・0x01 を付ける）
# 木を組み立てる処理（Merkle Root）は学生の課題（Notebook の C4-L2-4）
# ----------------------------------------------------------------------
def merkle_leaf_hash(item):
    """葉のハッシュ：SHA-256( 0x00 + canonical_json(item) の UTF-8 ) の 16 進数"""
    return hashlib.sha256(b"\x00" + canonical_json(item).encode("utf-8")).hexdigest()


def merkle_parent_hash(left, right):
    """親のハッシュ：SHA-256( 0x01 + 左の子のバイト列 + 右の子のバイト列 ) の 16 進数（左右の順番に意味がある）"""
    for h in (left, right):
        if not is_hash_string(h):
            raise ValueError(f"子のハッシュ値は 16 進数 64 文字にしてください: {h!r}")
    return hashlib.sha256(b"\x01" + bytes.fromhex(left) + bytes.fromhex(right)).hexdigest()


# ----------------------------------------------------------------------
# 合成データ
# ----------------------------------------------------------------------
USERS = ["alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi"]


def generate_transactions(n, seed, start_id=1):
    """教材用の合成取引を n 件作る（同じ seed なら同じ取引）。tx_id は "T00001" から連番。金額は 1〜100 の整数"""
    if not isinstance(n, int) or n < 0:
        raise ValueError("n は 0 以上の整数にしてください")
    rng = random.Random(seed)
    result = []
    for k in range(n):
        sender, receiver = rng.sample(USERS, 2)
        result.append({"tx_id": f"T{start_id + k:05d}", "sender": sender, "receiver": receiver,
                       "amount": rng.randint(1, 100)})
    return result


def split_into_blocks(transactions, per_block):
    """取引のリストを、per_block 件ずつのリストのリストに分ける（ブロックを作る前の準備）"""
    if not isinstance(per_block, int) or per_block < 1:
        raise ValueError("per_block は 1 以上の整数にしてください")
    return [transactions[i:i + per_block] for i in range(0, len(transactions), per_block)]


def block_timestamp(index):
    """教材用の timestamp：Genesis の 1 時間後から 1 時間ずつ（index 1 → 01:00）。24 を超えたら日付を進める"""
    day, hour = divmod(index, 24)
    return f"2026-04-{1 + day:02d}T{hour:02d}:00:00Z"


def load_json(name):
    """data/tiny/<name>.json を読む（取引のリスト・チェーン・期待される結果など）。毎回新しいコピーを返す"""
    path = DATA_DIR / "tiny" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"データがありません: {path.name}（list_datasets() で一覧を確認）")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def list_datasets():
    """data/tiny/ にあるデータの名前の一覧"""
    return sorted(p.stem for p in (DATA_DIR / "tiny").glob("*.json"))


def deep_copy(obj):
    """入れ子の辞書・リストを、元と共有しない完全なコピーにする（copy.deepcopy）"""
    return copy.deepcopy(obj)
