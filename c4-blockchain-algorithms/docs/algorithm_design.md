# C-4 設計メモ（教員用）

## 1. データ仕様

- 取引：`{"tx_id", "sender", "receiver", "amount"}`。amount は教材ポイントの正の整数。
- ブロック：`index`・`timestamp`（"YYYY-MM-DDThh:mm:ssZ" の文字列）・`transactions`・`previous_hash`・`nonce`・`difficulty`・`hash` の 7 フィールド（`bcdata.FIELD_TYPES`）。
- **ハッシュの対象は hash 以外の 6 フィールド**（`bcdata.HASH_FIELDS`）。`difficulty` も対象に含める（PoW の難易度を後から書きかえると hash が変わる）。
- シリアライズ：`json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)` の UTF-8（`bcdata.canonical_json`）。国際標準の canonical JSON と同一ではない。金額は整数。
- Genesis Block：index 0、timestamp "2026-04-01T00:00:00Z"、transactions []、previous_hash "0"×64、nonce 0、difficulty 0。hash = `eec91823…`（手で書いた JSON から hashlib で直接計算して確認）。PoW の対象外。
- チェーン：ブロックのリスト。関数は引数を変更しない（`append_block` は新しいリスト、`create_block` は取引を深いコピー、`rehash_from` は深いコピーを返す）。

## 2. Level 1 と Level 2 の関係

- Level 1 のブロックは nonce 0・difficulty 0。`validate_chain` は PoW を調べない。
- Level 2 の `validate_pow_chain(chain, difficulty_rule)` = `validate_chain` ＋ index 1 以降の **difficulty == 規則** かつ **先頭に規則の数の 0**。
  Level 1 のチェーンは規則 0 で True になる（Level 1 の正常なチェーンが Level 2 で意図せず不正にならない）。
- 保存された difficulty だけを信じない（`chain_pow_low_difficulty`：difficulty を 1 に下げて計算し直したチェーンは、validate_chain は通るが規則 2 では False）。

## 3. PoW

- 条件：16 進数の先頭に d 個の "0"（d は 0〜64）。成功確率 16⁻ᵈ、期待試行回数 16ᵈ（一様・独立の仮定）。Bitcoin の難易度の定義とは違う簡易モデル。
- `mine_block`：nonce を 0 から max_attempts − 1 まで。成功なら attempts = nonce + 1、打ち切りなら attempts = max_attempts・block None。元のブロックは変えない。同じブロックなら同じ結果。
- 集計（教員提供 `bcbench.run_mining_experiment`、学生の mine_block を引数で受け取る）：成功率、打ち切り数、成功だけの平均（かたよる）、**総試行回数 ÷ 成功数**（打ち切りを含む推定値）、理論値、ハッシュ速度。
  試行ごとに seed で取引を変えたブロック（`bcbench.random_block_factory`）。難易度は 0〜4（`bcdata.SAFE_DIFFICULTY`）、上限は 100 万回まで。
- 安全：Run All は d = 0〜3・5 試行・上限 20 万回。d = 4 は `RUN_DIFFICULTY_4 = True` のときだけ（参照実装で約 4 秒）。5 以上は理論値の表だけ。

## 4. 関数一覧（17 関数：必須 12・選択 5）

| TODO | 関数 | Level | 区分 | 学修目的 | 依存 | 難易度 | 想定の行数 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1-1 | calculate_block_hash | 1 | 必須 | ハッシュの対象とシリアライズ | bcdata | ★ | 5〜7 |
| L1-2 | create_genesis_block | 1 | 必須 | 仕様どおりの辞書 | L1-1 | ★ | 3〜5 |
| L1-3 | create_block | 1 | 必須 | 連結・深いコピー | L1-1 | ★★ | 6〜9 |
| L1-4 | append_block | 1 | 必須 | 条件の確認・非破壊 | L1-1 | ★★ | 8〜10 |
| L1-5 | validate_block | 1 | 必須 | 型・範囲・hash の再計算 | L1-1 | ★★ | 10〜15 |
| L1-6 | validate_chain | 1 | 必須 | 全体の整合性（線形） | L1-2・L1-5 | ★★ | 8〜11 |
| L1-7 | find_invalid_blocks | 1 | 必須 | 不整合の位置の列挙 | L1-2・L1-5 | ★★ | 8〜12 |
| L1-8 | rehash_from | 1 | 必須 | 改ざんを隠す操作（限界の実験） | L1-1 | ★★ | 6〜8 |
| L1-9 | find_transaction | 1 | 選択 | 線形探索 | なし | ★ | 5〜6 |
| L2-1 | meets_difficulty | 2 | 必須 | 条件判定・入力の検証 | bcdata | ★ | 5〜6 |
| L2-2 | mine_block | 2 | 必須 | 上限付きの探索・時間の測定 | L1-1・L2-1 | ★★★ | 15〜18 |
| L2-3 | validate_pow_chain | 2 | 必須 | 外の規則による検証 | L1-6・L2-1 | ★★ | 7〜9 |
| L2-4 | merkle_root | 2 | 必須 | 木の 1 段ずつの集約 | bcdata | ★★ | 6〜8 |
| L3-1 | remine_from | 3 | 選択 | 改ざんに必要な計算量 | L2-2 | ★★★ | 12〜15 |
| L3-2 | merkle_proof | 3 | 選択 | 兄弟ハッシュの収集 | bcdata | ★★★ | 12〜15 |
| L3-3 | verify_merkle_proof | 3 | 選択 | Proof の検証 | bcdata | ★★ | 8〜10 |
| L3-4 | merkle_root_any | 3 | 選択 | 奇数個の扱いとその問題 | bcdata | ★★ | 7〜9 |

必須の 12 関数は選択の関数に依存しない（`scripts/run_reference_check.py` の 2b で確認）。行数は参照実装の行数をもとにした目安。

## 5. Merkle Tree の計算量（必須の理論比較）

N が 2 のべき乗の完全二分木：葉 N 回 ＋ 内部ノード N − 1 回 ＝ Root の構築 2N − 1 回（O(N)、全取引から作り直す場合も同じ）。
包含証明の検証 1 + log₂N 回（O(log N)、信頼できる Root が必要）。既存の木を保持していれば 1 件の更新も 1 + log₂N 回。Proof の生成コストは木の持ち方による。
N が 2 のべき乗でないときは奇数個の段の規則で回数が変わるため、`bcbench.merkle_theory` は ValueError にする（理論の表は 2 のべき乗だけ）。
Merkle Proof の生成・検証の実装は選択（L3-2・L3-3）のまま。理論の比較と 4 つの考察（Notebook 7.3）は必須。

## 6. 設計上の判断

- **Notebook 中心**：TODO はすべて Notebook。`tests/notebook_tasks.py` が保存された Notebook の学生実装課題のセルだけを実行してテストする。
- **公開コードに解答を書かない**：ブロックのハッシュ計算・検証・マイニング・Merkle Root の組み立ては教員提供モジュールにも生成スクリプトにも書かない。
  Tiny データは参照実装（Git 外）で作り、期待される結果は**壊し方から決めた値**を書いて、参照実装がそれと一致することを確認した（`scripts/generate_datasets.py`）。
  Genesis の hash と Merkle Root の期待値は、手で書いた入力から hashlib で直接計算した値。作成途中、テストの補助コードが merkle_root の解答そのもの（段ごとのループ）になっていたので、事前に計算した値に置き換えた。
  第8章の Benchmark 2 のバイト数も、最初は L1-1 の核心（対象フィールドの選択）を含んでいたので、ブロック全体の JSON の長さに変えた。
- **find_invalid_blocks の意味**：検出された位置は、改ざんされた位置と一致しないことがある（`chain_tampered_rehash_one` は [3]）。
- **誤りの例 18 種類**（`solutions/student_mistakes.py`）。止まらなくなる誤り（上限を無視）は 30 万回で止めて検証する。
