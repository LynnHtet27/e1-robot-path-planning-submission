"""【教員用】Tiny データ（data/tiny/*.json）と期待される結果を作る

- 正しいチェーンを作るにはブロックのハッシュ計算が必要なので、教員用参照実装（solutions/、Git 管理外）を読み込んで使う。
  公開するこのスクリプトには、ハッシュ計算・検証・マイニングのコードを書かない（学生課題の解答になるため）。
- 期待される結果（expected_results.json）は、**どう壊したか**から決めた値を書く（参照実装の結果をそのまま写さない）。
  作った後に、参照実装の結果が期待と一致することを確かめる（一致しなければ止める）。
- すべて合成データ。何度実行しても同じファイルになる（seed 固定）。

使い方（c4-blockchain-algorithms ディレクトリで）:  python3 scripts/generate_datasets.py
"""

import copy
import importlib.util
import json
import sys
import time
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

import bcdata  # noqa: E402

OUT = PROJECT_DIR / "data" / "tiny"
POW_DIFFICULTY = 2


def load_reference():
    path = PROJECT_DIR / "solutions" / "reference_solutions.py"
    if not path.exists():
        raise SystemExit("solutions/reference_solutions.py（教員用参照実装）がないため、データを作れません")
    spec = importlib.util.spec_from_file_location("reference_solutions", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    namespace = {"bcdata": bcdata, "copy": copy, "time": time}
    for code in module.SOLUTIONS.values():
        exec(code, namespace)
    return namespace


def save(name, obj):
    (OUT / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main():
    ref = load_reference()
    OUT.mkdir(parents=True, exist_ok=True)
    txs = bcdata.generate_transactions(12, seed=11)
    save("transactions_tiny", txs)

    # 正常なチェーン（Level 1、PoW なし）：Genesis ＋ 4 ブロック × 3 取引
    chain = [ref["create_genesis_block"]()]
    for i, group in enumerate(bcdata.split_into_blocks(txs, 3), start=1):
        chain = ref["append_block"](chain, ref["create_block"](chain[-1], group, bcdata.block_timestamp(i)))
    expected = {}
    datasets = {"chain_valid": (chain, True, [])}

    t = copy.deepcopy(chain)
    t[2]["transactions"][0]["amount"] = 999                  # 取引の金額を変える（hash は計算し直さない）
    datasets["chain_tampered_amount"] = (t, False, [2])

    t1 = copy.deepcopy(t)
    t1[2]["hash"] = ref["calculate_block_hash"](t1[2])       # 変えたブロックの hash だけ計算し直す → 次とのつながりが切れる
    datasets["chain_tampered_rehash_one"] = (t1, False, [3])

    t2 = ref["rehash_from"](t, 2)                            # 後続も計算し直す → 内部の検証は通ってしまう
    datasets["chain_tampered_rehash_all"] = (t2, True, [])

    b = copy.deepcopy(chain)
    b[3]["previous_hash"] = bcdata.ZERO_HASH                 # つながりを壊し、自分の hash は計算し直す
    b[3]["hash"] = ref["calculate_block_hash"](b[3])
    b = ref["rehash_from"](b, 4)
    b[3]["previous_hash"] = bcdata.ZERO_HASH
    b[3]["hash"] = ref["calculate_block_hash"](b[3])
    b[4]["previous_hash"] = b[3]["hash"]
    b[4]["hash"] = ref["calculate_block_hash"](b[4])
    datasets["chain_bad_previous_hash"] = (b, False, [3])

    x = copy.deepcopy(chain)
    x[2]["index"] = 5                                        # index だけおかしい（hash・つながりは計算し直す）
    x = ref["rehash_from"](x, 2)
    datasets["chain_bad_index"] = (x, False, [2])

    m = copy.deepcopy(chain)
    del m[1]["nonce"]                                        # 必須のフィールドがない
    datasets["chain_missing_field"] = (m, False, [1])

    w = copy.deepcopy(chain)
    w[1]["index"] = "1"                                      # 型が違う（文字列の "1"）
    datasets["chain_wrong_type"] = (w, False, [1])

    g = copy.deepcopy(chain)
    g[0]["timestamp"] = "2026-03-31T00:00:00Z"               # Genesis Block を変え、全体を計算し直す
    g = ref["rehash_from"](g, 0)
    datasets["chain_bad_genesis"] = (g, False, [0])

    d = copy.deepcopy(chain)
    del d[2]                                                 # ブロックを 1 つ削除
    datasets["chain_deleted_block"] = (d, False, [2, 3])

    s = copy.deepcopy(chain)
    s[2], s[3] = s[3], s[2]                                  # ブロックの順番を入れ替える
    datasets["chain_swapped_blocks"] = (s, False, [2, 3, 4])

    # PoW 付きチェーン（difficulty 2）
    pow_chain = [ref["create_genesis_block"]()]
    for i, group in enumerate(bcdata.split_into_blocks(txs[:9], 3), start=1):
        result = ref["mine_block"](ref["create_block"](pow_chain[-1], group, bcdata.block_timestamp(i)), POW_DIFFICULTY, 1_000_000)
        assert result["success"]
        pow_chain = ref["append_block"](pow_chain, result["block"])
    pow_expected = {"chain_pow_d2": (pow_chain, True, [], {POW_DIFFICULTY: True, 1: False, 3: False})}

    bn = copy.deepcopy(pow_chain)                            # nonce を変えて hash・つながりだけ計算し直す（PoW をやり直さない）
    bn[2]["nonce"] += 1
    bn = ref["rehash_from"](bn, 2)
    pow_expected["chain_pow_bad_nonce"] = (bn, True, [], {POW_DIFFICULTY: False})

    low = copy.deepcopy(pow_chain)                           # 取引を変え、難易度を 1 に下げてマイニングし直す
    low[2]["transactions"][0]["amount"] = 999
    result = ref["remine_from"](low, 2, 1, 1_000_000)
    assert result["success"]
    pow_expected["chain_pow_low_difficulty"] = (result["chain"], True, [], {POW_DIFFICULTY: False, 1: False})

    for name, (data, valid, invalid) in datasets.items():
        save(name, data)
        expected[name] = {"validate_chain": valid, "find_invalid_blocks": invalid}
    for name, (data, valid, invalid, pow_rules) in pow_expected.items():
        save(name, data)
        expected[name] = {"validate_chain": valid, "find_invalid_blocks": invalid,
                          "validate_pow_chain": {str(k): v for k, v in pow_rules.items()}}
    save("checkpoint", {"note": "chain_valid の最後のブロックについての信頼できる記録（実験 F）",
                        "length": len(chain), "last_index": chain[-1]["index"], "last_hash": chain[-1]["hash"]})
    save("transactions_invalid", [
        {"tx_id": "T90001", "sender": "alice", "receiver": "bob", "amount": 10},
        {"tx_id": "T90001", "sender": "carol", "receiver": "dave", "amount": 5},
        {"tx_id": "T90002", "sender": "erin", "receiver": "frank", "amount": -3},
        {"tx_id": "T90003", "sender": "grace", "receiver": "grace", "amount": 7},
    ])
    expected["genesis_hash"] = "eec91823e4a06b166367d100947591da43a2b89a4a8e5bc2adf532b2b28211ce"
    save("expected_results", expected)

    # 参照実装が、壊し方から決めた期待と一致するかを確かめる
    assert ref["create_genesis_block"]()["hash"] == expected["genesis_hash"]
    for name in list(datasets) + list(pow_expected):
        data = bcdata.load_json(name)
        assert ref["validate_chain"](data) == expected[name]["validate_chain"], name
        assert ref["find_invalid_blocks"](data) == expected[name]["find_invalid_blocks"], name
        for rule, value in expected[name].get("validate_pow_chain", {}).items():
            assert ref["validate_pow_chain"](data, int(rule)) == value, (name, rule)
    print(f"作成: {len(bcdata.list_datasets())} ファイル（{sum(p.stat().st_size for p in OUT.glob('*.json')):,} バイト）。参照実装は期待と一致")


if __name__ == "__main__":
    main()
