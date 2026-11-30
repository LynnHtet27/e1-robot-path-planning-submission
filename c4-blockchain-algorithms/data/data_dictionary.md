# データ辞書

## 取引（transaction）

| フィールド | 型 | 単位・形式 | 説明 |
| --- | --- | --- | --- |
| `tx_id` | str | `T` ＋ 5 桁の数字 | 取引の ID（合成データでは重複しない） |
| `sender` | str | 架空の名前 | 送る人（alice・bob など 8 人の架空の名前） |
| `receiver` | str | 架空の名前 | 受け取る人（sender とは別） |
| `amount` | int | 教材ポイント | 1〜100 の整数（小数は使わない） |

## ブロック（block）

| フィールド | 型 | 説明 |
| --- | --- | --- |
| `index` | int | チェーンの中の位置（Genesis Block は 0） |
| `timestamp` | str | `YYYY-MM-DDThh:mm:ssZ`（UTC）。Genesis は `2026-04-01T00:00:00Z`、index k は Genesis の k 時間後（`bcdata.block_timestamp`） |
| `transactions` | list | 取引のリスト |
| `previous_hash` | str | 直前のブロックの hash（16 進数 64 文字）。Genesis は `0` × 64 |
| `nonce` | int | PoW で変える整数（Level 1 では 0） |
| `difficulty` | int | PoW の難易度（Level 1 では 0） |
| `hash` | str | hash **以外**の 6 フィールドを決まった規則の JSON（`bcdata.canonical_json`）にして SHA-256 した値 |

## Tiny データ（`tiny/`）

生成：`scripts/generate_datasets.py`（教員用）。取引は `bcdata.generate_transactions(12, seed=11)`。
**期待される結果は、どう壊したかから決めた値**です（`tiny/expected_results.json`）。

| ファイル | ブロック数 | 内容 | validate_chain | find_invalid_blocks | validate_pow_chain |
| --- | ---: | --- | --- | --- | --- |
| `chain_valid.json` | 5 | 正常なチェーン（Genesis ＋ 4 ブロック × 3 取引、Level 1） | True | [] | - |
| `chain_tampered_amount.json` | 5 | ブロック 2 の取引の金額を 999 に変更（hash はそのまま） | False | [2] | - |
| `chain_tampered_rehash_one.json` | 5 | 上の変更の後、ブロック 2 の hash だけ計算し直した | False | [3] | - |
| `chain_tampered_rehash_all.json` | 5 | 上の変更の後、ブロック 2 から最後まで計算し直した（内部の検証は通る） | True | [] | - |
| `chain_bad_previous_hash.json` | 5 | ブロック 3 の previous_hash を 0×64 にし、hash とその後ろを計算し直した | False | [3] | - |
| `chain_bad_index.json` | 5 | ブロック 2 の index を 5 にし、そこから計算し直した | False | [2] | - |
| `chain_missing_field.json` | 5 | ブロック 1 の nonce フィールドを削除 | False | [1] | - |
| `chain_wrong_type.json` | 5 | ブロック 1 の index を文字列 "1" に変更 | False | [1] | - |
| `chain_bad_genesis.json` | 5 | Genesis Block の timestamp を変え、全体を計算し直した | False | [0] | - |
| `chain_deleted_block.json` | 4 | ブロック 2 を削除 | False | [2, 3] | - |
| `chain_swapped_blocks.json` | 5 | ブロック 2 と 3 を入れ替えた | False | [2, 3, 4] | - |
| `chain_pow_d2.json` | 4 | PoW 付きの正常なチェーン（difficulty 2、Genesis ＋ 3 ブロック） | True | [] | 規則 2: True, 規則 1: False, 規則 3: False |
| `chain_pow_bad_nonce.json` | 4 | ブロック 2 の nonce を 1 増やし、PoW をやり直さずに hash・つながりだけ計算し直した | True | [] | 規則 2: False |
| `chain_pow_low_difficulty.json` | 4 | ブロック 2 の金額を変え、difficulty 1 でマイニングし直した（規則 2 を満たさない） | True | [] | 規則 2: False, 規則 1: False |

そのほか：`transactions_tiny.json`（取引 12 件）、`transactions_invalid.json`（ID の重複・負の金額・自分への送金。発展課題用）、
`checkpoint.json`（`chain_valid` の最後のブロックの信頼できる記録。実験 F）、`expected_results.json`（上の期待される結果と、Genesis Block の hash）。
Genesis Block の hash `eec91823…` は、手で書いた JSON 文字列から hashlib で直接計算した値と一致することをテストで確かめています。
