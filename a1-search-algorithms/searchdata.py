"""A-1：探索実験のデータと探索要求（【教員提供コード】このファイルは編集しなくてよい）

■ データ（整数のリスト）
  sorted_unique(n)              : 0, 2, 4, ..., 2(n−1)（昇順・重複なし）。奇数を探すと必ず探索失敗になる
  shuffled_unique(n, seed)      : sorted_unique(n) と同じ値を、seed で並べかえた未整列のリスト
  sorted_with_duplicates(n, distinct, seed) : 昇順・重複あり（distinct 種類の値を合計 n 個）
  random_integers(n, low, high, seed)       : 範囲内のランダムな整数（未整列・重複あり）

■ 探索要求（探索する値のリスト）
  make_queries(a, q, kind, seed) : リスト a に対して q 個の探索値を作る。kind は QUERY_KINDS のどれか
    "hit"   : a の中の値を一様に選ぶ（探索成功）     "miss"   : a にない値（探索失敗）
    "mixed" : 成功と失敗を半分ずつ                     "first"・"middle"・"last" : 先頭・中央・末尾の位置の値
    "skewed": a の一部（先頭から 10% の値）を 80% の確率で選ぶ（探索要求が一部の値に集中する）
  ※「データの値の分布」と「探索する値（位置）の分布」は別のものです。
  linear_expected(n, p)          : 線形探索の平均の探索回数の理論値 p(N+1)/2 + (1−p)N

すべて合成データで、乱数は seed で固定できる（同じ seed なら同じ結果）。データを作る時間は、探索の時間に含めないこと。
"""

import json
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
QUERY_KINDS = ("hit", "miss", "mixed", "first", "middle", "last", "skewed")


def _check_n(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError(f"n は 0 以上の整数にしてください: {n!r}")


def sorted_unique(n):
    """昇順・重複なしの n 個の偶数 0, 2, 4, ..., 2(n−1)"""
    _check_n(n)
    return list(range(0, 2 * n, 2))


def shuffled_unique(n, seed):
    """sorted_unique(n) と同じ値を seed で並べかえた未整列のリスト"""
    data = sorted_unique(n)
    random.Random(seed).shuffle(data)
    return data


def sorted_with_duplicates(n, distinct, seed):
    """distinct 種類の値（0, 10, 20, ...）を合計 n 個、昇順に並べたリスト（重複あり）"""
    _check_n(n)
    if not isinstance(distinct, int) or distinct < 1:
        raise ValueError("distinct は 1 以上の整数にしてください")
    rng = random.Random(seed)
    return sorted(10 * rng.randrange(distinct) for _ in range(n))


def random_integers(n, low, high, seed):
    """low 以上 high 以下のランダムな整数 n 個（未整列・重複あり）"""
    _check_n(n)
    rng = random.Random(seed)
    return [rng.randint(low, high) for _ in range(n)]


def make_queries(a, q, kind, seed=0):
    """リスト a に対する q 個の探索値を作る（kind は QUERY_KINDS）。a は変更しない"""
    if kind not in QUERY_KINDS:
        raise ValueError(f"kind は {QUERY_KINDS} のどれかです: {kind!r}")
    if not isinstance(q, int) or q < 0:
        raise ValueError("q は 0 以上の整数にしてください")
    rng = random.Random(seed)
    values = list(a)
    if kind != "miss" and not values:
        raise ValueError("空のリストからは成功する探索値を作れません")
    present = set(values)
    biggest = max(values) if values else 0

    def missing():
        while True:
            x = rng.randint(-10, biggest + 10)
            if x not in present:
                return x

    ordered = sorted(values) if values else []
    if kind == "hit":
        return [rng.choice(values) for _ in range(q)]
    if kind == "miss":
        return [missing() for _ in range(q)]
    if kind == "mixed":
        return [rng.choice(values) if rng.random() < 0.5 else missing() for _ in range(q)]
    if kind in ("first", "middle", "last"):
        position = {"first": 0, "middle": (len(values) - 1) // 2, "last": len(values) - 1}[kind]
        return [values[position]] * q
    hot = ordered[:max(1, len(ordered) // 10)]                 # "skewed"
    return [rng.choice(hot) if rng.random() < 0.8 else rng.choice(values) for _ in range(q)]


def load_tiny(name):
    """data/tiny/<name>.json を読み、新しいリストを返す"""
    path = DATA_DIR / "tiny" / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"データがありません: {path.name}（list_tiny() で一覧を確認）")
    with open(path, encoding="utf-8") as f:
        return json.load(f)["values"]


def list_tiny():
    """data/tiny/ にあるデータの名前の一覧"""
    return sorted(p.stem for p in (DATA_DIR / "tiny").glob("*.json"))


def linear_expected(n, p):
    """線形探索の平均の探索回数の理論値 E[C] = p(N+1)/2 + (1−p)N
    （重複のない n 個、確率 p で成功し、成功するときは位置を一様に選ぶ場合。p = 0.5 なら (3N+1)/4）"""
    _check_n(n)
    if not 0 <= p <= 1:
        raise ValueError("p は 0 以上 1 以下にしてください")
    return p * (n + 1) / 2 + (1 - p) * n if n else 0.0


def linear_theory(n):
    """線形探索の探索回数の理論値（重複のない n 個、成功する値を一様に選ぶ場合の平均と、失敗・最悪の回数）"""
    _check_n(n)
    return {"n": n, "best": 1 if n else 0, "average_hit": (n + 1) / 2 if n else 0.0, "miss": n, "worst": n}
