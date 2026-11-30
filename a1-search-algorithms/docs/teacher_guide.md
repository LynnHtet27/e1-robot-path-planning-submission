# A-1 教員用ガイド

## 開発・検証の手順（a1-search-algorithms で）

```
<python> scripts/build_notebook.py [--force]          # Notebook を生成（正本はこのスクリプト）
<python> -m unittest discover -s tests                 # 未実装ならスキップ多数で OK
<python> scripts/run_reference_check.py [--notebook]   # 未実装・参照実装・必須だけ・親フォルダ・matplotlib なし・誤りの例
python3 scripts/build_student_package.py --force       # dist/a1-search-algorithms-starter.zip
```

`<python>` は nbformat・nbclient・ipykernel がある Python（開発環境では `../c1-web-attack-detection/.venv/bin/python`）。

## 参照実装・誤りの例（Git 管理外）

- `solutions/reference_solutions.py`：11 関数の完成版と `REQUIRED`（必須 6）。
- `solutions/student_mistakes.py`：典型的な誤り（探索回数の数え間違い、最後の一致位置、`while pl < pr`、`pl = pc` による無限ループ、空リストの IndexError、比較演算子の回数、`ceil(log2 n)`・`int(log2 n) + 1` の誤差、平均の分母、0 での割り算、ceil による損益分岐点の誤り など）。
- `solutions/` を失うと再作成が必要。学生に配布しない・公開リポジトリにコミットしない。

## 評価方針（正式な配点は教員が決める）

線形探索・二分探索を正しく実装しただけでは研究活動として十分ではない。次を重視する：
アルゴリズムの理解／実装の正しさ／コードの説明／テストケースの追加／実験条件の設計／計算量の理解／理論値と実測値の比較／
ソートを含む総コストの理解／損益分岐点の分析／結果の考察／独自開発／チーム全員の実装への参加。

探索アルゴリズムは通常授業で扱い、授業用 Notebook（`programming-lab-algo`、公開）に探索回数つきの完成コードがあるため、
Level 1 のコードへのアクセスを防ぐことはできない。評価では説明・条件変更への対応・テストの追加・実験・考察・独自開発を重視する。
旧版（7e2966d）の公開履歴には、探索アルゴリズムの完成コードは含まれていない（教科書コードを import する starter とテストのみ）。

## 採点・指導の観点（例）

- 探索回数の定義どおりか（二分探索の 1 回 = 中央の要素 1 個）。空のリスト・1 個・重複。
- 理論値（(N+1)/2、N、⌊log₂N⌋ + 1）と実測の比較を、根拠つきで説明しているか。
- 時間の測定でデータ生成を除き、正しさを確かめ、中央値を使い、条件を記録しているか。
- 損益分岐点の解釈（N によって変わる、実装（Python と C）の影響、測定誤差、データが変わる場合）。
- 独自開発に研究仮説・テスト・比較実験・限界があるか。

## よくある誤解

- 「二分探索は常に速い」：ソートの時間と Q を含めると、Q が小さければ線形探索が有利。
- 「O(log N) の探索回数 = log₂N」：最悪は ⌊log₂N⌋ + 1。
- 「set・dict は必ず O(1)」：平均的な場合。作る時間・メモリ・範囲検索に向かない点もある。
- 「補間探索は O(log log N)」：値が一様に分布している場合などの仮定のもと。
