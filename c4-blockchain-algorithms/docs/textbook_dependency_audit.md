# C-4 既存教材の監査（Phase 0）

監査日：2026-11-30　対象：`c4-blockchain-algorithms/`（main `14b30d5` 時点。C-4 の最終変更は初回コミット `7e2966d`）

## 1. 既存教材の概要

| 項目 | 内容 |
| --- | --- |
| 正式名称 | C4：ブロックチェーンの仕組みと計算量（ディレクトリ名・課題名を維持。英語の副題 Blockchain を追加） |
| 研究テーマ | 全データを調べる検証と、Merkle Proof による特定データの包含検証の、計算量・ハッシュ計算回数の比較 |
| 既存 RQ | RQ1 ハッシュで改ざんを検出できるのはなぜか／RQ2 Merkle Tree は何を効率化するか／RQ3 データ件数 N と計算量の関係 |
| Core | 1〜10：簡易ブロックチェーンの実行、ブロックの連結、改ざんによる不一致、Merkle Tree の構築、Root、Proof の理解、N とハッシュ回数、全件検証と Proof の理論比較、表・グラフ、理論と実測 |
| Advanced | A Merkle Proof の実装／B 増分更新／C 改ざん位置と検証コスト／D Merkle Tree の一般化／E 実用ブロックチェーンとの違い（PoW・PoS・電子署名は調査のみ） |
| 形式 | `.py` 5 本（`blockchain.py`・`merkle_tree.py`・`complexity.py`・`benchmark.py`・`starter.py`）、テスト 3 本、README。Notebook なし。データファイルなし |
| 完成・未実装 | ハッシュチェーン一式・Merkle Tree の構築と Root・計算量の理論値は**完成**。TODO は `generate_proof`・`verify_proof`・`update_leaf` とコメントの実験 |
| 外部依存 | 標準ライブラリのみ（hashlib・json・copy） |
| 学生数 | 既存資料に記載なし → 3 名を想定 |

## 2. 教科書サンプルコードへの依存

| ファイル | 関数・クラス | 依存コード | 使用目的 | 改訂方法 |
| --- | --- | --- | --- | --- |
| （すべての `.py`） | — | **なし**（教科書のコードを import していない） | — | 対応不要 |
| `textbook/__init__.py` | — | 空ファイル | 教科書コードを置く場合の受け皿 | 追跡を外した（`git rm`） |
| `README.md` | 冒頭の注意・8 章 | 教科書の第3・5・9章を「参考」として説明（コピー・import なし） | 授業との関連 | 新 README の「参考文献（任意）」に整理 |

- ローカルにも C-4 の教科書コードはない（`textbook/` にあったのは追跡済みの空の `__init__.py` だけ）。削除すべきローカルファイルはない。
- 既存コードは教科書のコピーではない（独自の実装。Merkle Tree は RFC 6962 の接頭辞の考え方を利用）。

## 3. 公開済みの完成コード（既知の問題）

初回コミット `7e2966d`（公開済み）に、次の完成コードがある。履歴は書き換えていない。

| ファイル | 関数 | 重複する新しい TODO | 教育上の影響 |
| --- | --- | --- | --- |
| `blockchain.py` | `compute_hash`・`make_block` | C4-L1-1 `calculate_block_hash`、L1-3 `create_block` | ハッシュの対象（index・data・previous_hash の 3 つ）が新しい仕様（6 フィールド）と違うので、そのままでは通らない |
| `blockchain.py` | `create_genesis_block`・`add_block`・`create_chain` | L1-2・L1-4 | 形が違う（data は文字列、nonce・difficulty なし、add_block は破壊的） |
| `blockchain.py` | `find_problems`・`is_valid_chain`・`tamper_data` | L1-6・L1-7 | 考え方は同じ。写すだけでは新しい仕様の型・範囲の検証が足りない |
| `merkle_tree.py` | `leaf_hash`・`parent_hash`・`build_tree`・`merkle_root` | L2-4 `merkle_root` | bytes で扱う点が違うが、考え方はほぼ同じ |
| `complexity.py` | 理論値の関数 | （教員提供の `bcbench.merkle_theory` に整理） | 影響なし（もともと教員提供） |

評価では、コードの理解・処理の説明・テストの追加・実験条件の変更・考察・セキュリティ上の限界の理解・独自開発を重視する（`docs/teacher_guide.md`）。

## 4. 既存 RQ・課題と新教材の対応

| 既存 | 新教材 |
| --- | --- |
| RQ1 ハッシュによる改ざん検出 | RQ1（データの同一性）・RQ2（連結と整合性）・RQ3（検出と限界）、Level 1、第5章の実験 A〜F |
| RQ2 Merkle Tree は何を効率化するか | RQ5、第7章：**Merkle Root は必須（L2-4）**、Proof の生成・検証は選択（L3-2・L3-3、既存の Advanced A と同じ扱い） |
| RQ3 データ件数と計算量 | 第7章の理論値（`bcbench.merkle_theory`）、第8章の Benchmark 1〜5 |
| Core 1〜3（チェーン・連結・改ざん） | Level 1（8 関数）、第5章 |
| Core 4〜8（Merkle Tree・Root・Proof の理解・理論比較） | L2-4、第7章の理論値と注意 |
| Core 9・10（表・グラフ・理論と実測） | 第8章 |
| Advanced A・B・D | L3-2・L3-3・L3-4、発展課題 |
| Advanced C（改ざん位置と再計算コスト） | L1-8 `rehash_from`（必須）・L3-1 `remine_from`（選択）、第5・6章 |
| Advanced E（実用との違い・PoW は調査のみ） | **PoW を Level 2 の必須に変更**（今回の改訂方針）。5.3 の表（整合性・真正性・認証・妥当性の区別）、発展課題 |
| （なし） | RQ4（PoW の難易度と計算コスト） |

**判断**：今回の方針案では Merkle Tree は Level 3（選択）だったが、既存教材では Merkle Root と計算量の比較が Core の中心だったため、
「既存の教育目的を優先して統合する」に従い、Merkle Root を必須（Level 2）に残した。Proof の実装は既存どおり選択。

## 5. 旧ファイルの扱い（削除して、履歴から復元できる）

| 旧ファイル | 分類 | 扱い |
| --- | --- | --- |
| `blockchain.py`・`merkle_tree.py` | 旧完成コード | 削除（新しい学生課題は Notebook の中） |
| `complexity.py` | 教員提供の理論値 | 削除（`bcbench.merkle_theory` に整理） |
| `benchmark.py`・`starter.py` | 実行例・TODO | 削除（Notebook 第5〜8章に移行） |
| `tests/test_*.py`（3 本） | 旧テスト | 削除（新しいテストは `tests/`） |
| `README.md` | 旧 README | 新 README に書き直し |
| `textbook/__init__.py` | 空ファイル | 削除 |

すべて作業開始時点で初回コミット `7e2966d` と同じ内容（未変更）だった。教員独自の追加資料はなかった。復元方法は `docs/teacher_guide.md`。
