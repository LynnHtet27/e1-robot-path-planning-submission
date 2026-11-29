# B-1 既存教材の監査と教科書依存の解消（Phase 0）

監査日：2026-11-30　対象：`b1-rubiks-cube-solving/`（main `a0cabb8` 時点、B-1 の最終変更は初回コミット `7e2966d`）

## 1. 既存教材の概要

| 項目 | 内容 |
| --- | --- |
| 正式な課題名 | B1：ルービックキューブの解法アルゴリズムと計算量の比較（ディレクトリ名・課題名とも維持） |
| 既存 RQ | RQ1 状態空間の巨大化（3×3×3 と 4×4×4）／RQ2 N×N×N への一般化／RQ3 探索アルゴリズムの効率（BFS・双方向BFS・A*・IDA*・段階的解法） |
| 課題構成 | Core Research 1〜7（状態数比較、N×N×N の基礎考察、2×2×2 の BFS 実行、スクランブル長と探索量、BFS と別手法の比較、表・グラフ、理論と実測）、Advanced A〜D（状態空間の定量化、N×N×N、探索アルゴリズムの実装、段階的解法） |
| キューブモデル | `cube.py`：2×2×2 のみ（24 ステッカーのタプル、3 次元回転で移動表を作る独自実装、R/U/F の 9 操作、DBL 固定） |
| 探索 | `search.py`：**BFS は完成実装**（教科書の `FixedQueue` をキューに使用）。双方向BFS・A*・IDA*・ヒューリスティックは `NotImplementedError` |
| 状態数 | `state_space.py`：2×2×2・3×3×3・4×4×4 の式（完成）、`states_nxnxn` は TODO |
| テスト | `tests/test_cube.py`（11 件）、`tests/test_search.py`（8 件、BFS の完成実装を検査） |
| 外部依存 | 標準ライブラリのみ（教科書の `fixed_queue.py` を除く） |
| 学生の学修段階との適合 | 2×2×2 だけでは「3×3×3 を中心」という新方針に合わない。BFS が完成済みで、学生がキュー・訪問済み管理を実装する機会がない |

## 2. 教科書サンプルコードへの依存

| ファイル | 該当箇所 | 依存している機能 | 教科書コードがないと | 代替方法（今回の改訂） |
| --- | --- | --- | --- | --- |
| `search.py` | 16 行 `from textbook.fixed_queue import FixedQueue`、41 行 `FixedQueue(max_states)` | BFS のキュー（リングバッファの固定長キュー） | `import search` が `ModuleNotFoundError` で失敗 → `starter.py`・`tests/test_search.py` が実行できない | BFS を学生課題にし、標準ライブラリの `collections.deque` を使う。リングバッファのキューの自作は Level 3（L3-7）の選択課題 |
| `textbook/__init__.py` | 空ファイル | `textbook` パッケージとして import するため | — | 追跡を外した（`git rm`）。B-1 は `textbook/` を使わない |
| `README.md` | 「7. 教科書との関連」「教科書サンプルコードの準備（GitHub から clone した場合）」 | 学生に `chap04/fixed_queue.py` のダウンロードと配置を要求 | — | 削除。教科書は「15. 参考文献（任意）」に移した |
| `starter.py`・`tests/test_search.py` | `import search` 経由 | 同上 | 実行できない | 教科書に依存しない形に書き直した |

教科書を import しているのは `search.py` の 1 か所だけ。教科書のコードがないと実行できない機能は「BFS（とそれを使う starter.py・テスト）」だけで、キューブのモデル（`cube.py`）と状態数（`state_space.py`）は教科書に依存していない。

## 3. 著作権・ライセンス・Git 履歴

- 教科書の `fixed_queue.py` は、ルートの `.gitignore`（`**/textbook/**/*.py`）で除外されており、**Git の履歴に一度も含まれていない**（`git log --all -- '*fixed_queue*'` は空の `__init__.py` を含む初回コミットだけ）。
  教員のローカルには `textbook/fixed_queue.py` が残っている（Git 管理外。今回は削除していない。配布物にも含めない）。
- 既存の `cube.py`・`search.py`・`state_space.py`・テストは、教科書のコードのコピーではない（3 次元回転による移動表など、教科書にない独自の実装）。今回の基盤コードは、既存 `cube.py` の方式を N×N×N の外側の面の回転に一般化して書き直したもので、教科書のコードは使っていない。
- **公開済みの履歴（`7e2966d`）に、2×2×2 版の BFS の完成実装（`search.bfs`、`_reconstruct_path`）が残っている。** 今回の Level 1（`bfs`・`reconstruct_path`）の解答に近い。
  F-1 と同じ方針で履歴は書き換えていない。学生が参照した場合に備え、TASKS の評価（説明・テスト・実験・独自開発）で理解を確かめる運用を推奨する（教員判断事項）。

## 4. 既存コードの再利用

| 既存 | 扱い |
| --- | --- |
| `cube.py`（2×2×2） | 方式（ステッカーを座標と法線で表し 90 度回転）を再利用し、N×N×N（外側の面）に一般化。2×2×2 の規約（R/U/F 9 操作、DBL 固定）と展開図の並び順は維持 |
| `search.bfs` | 学生課題に変更（完成実装は配布物から削除し、参照実装は `solutions/`（Git 外）へ） |
| `search.py` の双方向BFS・A*・IDA* の TODO | 双方向BFS は Level 2（選択）、A*・IDA*・ヒューリスティックは `advanced_search.py`（Level 3） |
| `state_space.py` | 維持。単純な色の塗り方の数（`sticker_colorings`）を追加 |
| `tests/` | `test_cube.py` を 3×3×3 中心に拡充（手で求めた移動先のテストを追加）、`test_search.py` を学生課題用に書き直し、`test_benchmark.py` を追加 |
| README の状態数・N×N×N・段階的解法・評価指標・GitHub の進め方 | README と Notebook 第8・9章に統合。教員が未コミットで編集していた 2 か所（一般式の注記、GitHub の「推奨」の文）はそのまま反映 |

## 5. 既存 RQ と改訂後 RQ の対応

| 既存 | 改訂後 | 位置 |
| --- | --- | --- |
| RQ1 状態空間の巨大化 | RQ4（状態空間の規模と一般化） | Notebook 第8章、README 10 章 |
| RQ2 N×N×N への一般化 | RQ4 | 第8章、Level 3 L3-12 |
| RQ3 探索アルゴリズムの効率 | RQ2（探索による解法）・RQ3（探索性能と計算量） | 第5〜7章、Level 3 |
| （なし） | RQ1（状態表現） | 第2〜4章 |

既存の Core Research 1〜7 と Advanced A〜D の内容は、Level 1・2 の必須課題（実装・実験・理論）と Level 3 の選択課題に含めた（Advanced A の「全状態の列挙にかかる時間」は第8章の練習、Advanced D は L3-11）。
