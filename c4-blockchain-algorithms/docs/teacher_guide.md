# C-4 教員用ガイド

## 1. 教材の使い方

- 学生は `C4_blockchain_starter.ipynb` だけを編集する（17 関数：必須 12・選択 5、独自開発は必須）。`.py` は教員提供。
- 配布：GitHub のモノレポの `c4-blockchain-algorithms/`、または LMS の `dist/c4-blockchain-starter.zip`（`python3 scripts/build_student_package.py --force`）。

| 区分 | 内容 |
| --- | --- |
| 教員提供 | `bcdata.py`（仕様・シリアライズ・SHA-256・Merkle の葉と親・合成データ）、`bcviz.py`、`bccheck.py`、`bcbench.py`（測定・PoW 実験の集計・Merkle の理論値）、`data/tiny/`、`tests/` |
| 学生実装 | Notebook の【学生実装課題】セル（`docs/algorithm_design.md` 4 章の一覧） |
| 教員用（Git 管理外） | `solutions/reference_solutions.py`（17 関数）、`solutions/student_mistakes.py`（誤りの例 18 種類） |
| 教員用（Git 管理） | `scripts/build_notebook.py`（Notebook の正本）、`scripts/generate_datasets.py`（参照実装が必要）、`scripts/build_student_package.py`、`scripts/run_reference_check.py` |

検証：`<python> scripts/run_reference_check.py --notebook`（未実装・必須だけ・全部・親フォルダ・matplotlib なし・誤りの例）。

## 2. 評価の観点（配点は後日）

既存の公開コード（`7e2966d`）を写すだけでは高い評価にならないよう、次を重視する。

- 実装したコードを理解し、アルゴリズムを説明できる（なぜ hash を対象から外すか、なぜ保存された hash を信じないか など）
- 改ざん検出実験を行い、ハッシュチェーンの限界（実験 D）を説明できる
- PoW の理論値（16ᵈ）と実測値を比べ、ばらつき・打ち切りを踏まえて説明できる
- Merkle Tree の計算量（Root の構築 O(N)、包含証明の検証 O(log N)）と、Root の一致で保証されること・されないことを説明できる
- チームの全員が実装に参加している（コミットの記録・発表での説明）
- テストケースを追加できる（`check` や `tests/`）
- 実験の条件（難易度・試行回数・上限・データ）を変えて比較できる
- 結果を考察できる（理論値とのずれ、打ち切りの扱い）
- セキュリティ上の限界（整合性・真正性・認証・妥当性・合意の違い、PoW でも改ざんが不可能にはならないこと）を理解している
- 独自開発（必須）の問題設定・評価・限界

## 3. 想定される誤り（`solutions/student_mistakes.py` で検出を確認済み）

hash を対象に含める、previous_hash を設定しない、浅いコピー、保存された hash を信じる、previous_hash を調べない、最後のブロックだけ調べる、
Genesis を調べない、index を調べない、元のチェーンを書き換える、0 の個数で判定する、nonce を更新しない、上限を無視する、試行回数を 1 少なく数える、
打ち切りを成功とする、保存された difficulty を信じる、Merkle で 2 のべき乗以外を受け付ける、Merkle の左右を逆にする、探索で位置を誤る（選択）。

旧教材の完成コードについて：過去の Git 履歴は書き換えない。現在の公開ツリーに旧完成コードを戻さない（`legacy/` も作らない）。`solutions/` は Git 管理外、配布 ZIP に完成解答を含めない（2026-11-30 確定）。

## 4. 旧教材の所在と復元方法

改訂前の C4（`blockchain.py`・`merkle_tree.py`・`complexity.py`・`benchmark.py`・`starter.py`・`tests/` 3 本・`README.md`・`textbook/__init__.py`）は、
作業開始時点で初回コミット `7e2966d` と同じ内容で、今回のブランチで削除した（`legacy/` には残していない）。

- 読むだけ：`git show 7e2966d:c4-blockchain-algorithms/blockchain.py`
- フォルダごと取り出す：`git archive 7e2966d c4-blockchain-algorithms | tar -x -C <空のフォルダ>`（作業ツリーは変えない）
- ローカルの教科書コード：C-4 にはない（削除したものはない）。

## 5. 未検証事項

Windows ネイティブでの Notebook、Python 3.13・3.14、VS Code での操作、Google Colab、学生による試行（作業時間・難易度）。
