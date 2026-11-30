# a1-search-algorithms

チーム課題-A1用の Jupyter Notebook です。

| Notebook | 内容 |
|---|---|
| `linear_search.ipynb` | 線形探索（while文・for文）、探索過程の表示、演習、計算量 O(n) |
| `binary_search.ipynb` | 二分探索（`pl` / `pc` / `pr`）、探索範囲の可視化、演習、計算量 O(log n) |

両方の Notebook の最後に、線形探索と二分探索の比較回数・実行時間を比べる共通の実験があります。

## 必要な環境

- Python 3.13
- VSCode + Jupyter 拡張機能
- `ipykernel`、`matplotlib`（グラフ表示のみに使用）

```bash
pip install ipykernel matplotlib
```

## 使い方

1. VSCode でこのフォルダを開き、`.ipynb` ファイルを開く。
2. 右上の「カーネルの選択」で Python 環境を選ぶ。
3. `Shift + Enter` でセルを上から順に実行する。
