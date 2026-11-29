"""C-2：ネットワークのデータと生成（【教員提供コード】このファイルは編集しなくてよい）

ネットワークは「ノードの一覧」と「エッジ（リンク）の一覧」で表す。
    nodes = [0, 1, 2, 3]
    edges = [(0, 1), (1, 2), (2, 3)]        # 無向・重みなし。(u, v) と (v, u) は同じエッジ
隣接リスト（dict）を作るのは学生の課題（Notebook の C2-L1-1 build_adjacency_list）。
このファイルの関数は、隣接リストではなく (nodes, edges) を返す。

■ 生成するエッジの約束
  - 無向・重みなし・単純グラフ：自己ループ（u -- u）と重複エッジは作らない
  - エッジは (小さい番号, 大きい番号) の形にして、番号の順に並べる（毎回同じ結果になる）
  - ランダムなモデルは seed を指定すると毎回同じグラフになる（seed を記録すること）

■ データセット（data/。詳しくは data/data_dictionary.md）
  Mini  : Notebook の中に直接書いた 4〜10 ノードのグラフ（MINI_GRAPHS）
  Tiny  : data/tiny/ の固定の合成ネットワーク（10〜30 ノード）
  Small : data/small/ の固定の合成ネットワーク（400 ノード）
  すべて教材用に作った**合成データ**で、実在する通信網・交通網の観測データではない。
"""

import csv
import random
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"


def _normalize(edges):
    """自己ループと重複を除き、(小, 大) の形にして並べる"""
    result = set()
    for u, v in edges:
        if u != v:
            result.add((u, v) if u < v else (v, u))
    return sorted(result)


# ----------------------------------------------------------------------
# 規則的なネットワーク（基本演習）
# ----------------------------------------------------------------------
def path_graph(n):
    """パス型：0 -- 1 -- 2 -- ... -- n-1 と一列につなぐ"""
    return list(range(n)), [(i, i + 1) for i in range(n - 1)]


def cycle_graph(n):
    """リング型（サイクル）：パス型の両端（n-1 と 0）もつなぐ。n ≥ 3"""
    if n < 3:
        raise ValueError("リング型は 3 ノード以上にしてください")
    return list(range(n)), _normalize([(i, (i + 1) % n) for i in range(n)])


def star_graph(n):
    """スター型：ノード 0（中心）と、ほかのすべてのノードをつなぐ（n ノード、n-1 エッジ）"""
    return list(range(n)), [(0, i) for i in range(1, n)]


def grid_graph(rows, cols):
    """メッシュ型（格子）：rows × cols のマス目の上下左右の隣どうしをつなぐ。
    ノード番号は左上から行ごとに 0, 1, 2, ...（3×3 なら 0〜8）。すべてのノードを直接つなぐ完全グラフではない。
    """
    nodes = list(range(rows * cols))
    edges = []
    for r in range(rows):
        for c in range(cols):
            node = r * cols + c
            if c + 1 < cols:
                edges.append((node, node + 1))
            if r + 1 < rows:
                edges.append((node, node + cols))
    return nodes, _normalize(edges)


def complete_graph(n):
    """完全グラフ（フルメッシュ）：すべてのノードの組をつなぐ（n(n-1)/2 エッジ）"""
    return list(range(n)), [(u, v) for u in range(n) for v in range(u + 1, n)]


# ----------------------------------------------------------------------
# ランダムなネットワーク（応用演習）
# ----------------------------------------------------------------------
def random_gnp(n, p, seed):
    """Erdős–Rényi 型 G(n, p)：すべてのノードの組を、それぞれ確率 p でつなぐ。
    エッジ数は毎回ばらつく。連結になるとは限らない。計算時間は O(n²)（n は数千まで）。
    """
    rng = random.Random(seed)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
    return list(range(n)), edges


def random_gnm(n, m, seed):
    """Erdős–Rényi 型 G(n, m)：異なるノードの組を、ちょうど m 本ランダムに選んでつなぐ（エッジ数を決めて比べたいとき）"""
    if m > n * (n - 1) // 2:
        raise ValueError("エッジ数 m が多すぎます")
    rng = random.Random(seed)
    chosen = set()
    while len(chosen) < m:
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            chosen.add((min(u, v), max(u, v)))
    return list(range(n)), sorted(chosen)


def watts_strogatz(n, k, p, seed):
    """Watts–Strogatz 型（スモールワールド）：
    1. リング状に並べ、各ノードを左右 k/2 個ずつの近いノードとつなぐ（エッジ数 n×k/2）
    2. 各エッジを確率 p で「片方の端をランダムなノードにつなぎかえる」（自己ループ・重複になる場合はつなぎかえない）
    p = 0 なら規則的なリング格子、p = 1 に近いほどランダム。エッジ数は変わらない。
    """
    if k % 2 or not 0 < k < n:
        raise ValueError("k は n より小さい正の偶数にしてください")
    rng = random.Random(seed)
    edges = set()
    for u in range(n):
        for j in range(1, k // 2 + 1):
            v = (u + j) % n
            edges.add((min(u, v), max(u, v)))
    for j in range(1, k // 2 + 1):
        for u in range(n):
            v = (u + j) % n
            if rng.random() < p:
                w = rng.randrange(n)
                new = (min(u, w), max(u, w))
                if w != u and new not in edges and (min(u, v), max(u, v)) in edges:
                    edges.remove((min(u, v), max(u, v)))
                    edges.add(new)
    return list(range(n)), sorted(edges)


def barabasi_albert(n, m, seed):
    """Barabási–Albert 型（優先的選択）：
    1. 最初は m + 1 ノードのスター型から始める
    2. 新しいノードを 1 つずつ加え、既存のノードの中から m 個を、次数（つながりの数）が大きいほど選ばれやすい確率で選んでつなぐ
    エッジ数は m × (n − m)。次数の大きいノード（ハブ）ができやすい。
    ※ 有限の大きさのグラフでは、次数分布を確かめずに「スケールフリーである」と断定しないこと。
    """
    if not 1 <= m < n:
        raise ValueError("1 ≤ m < n にしてください")
    rng = random.Random(seed)
    edges = [(0, i) for i in range(1, m + 1)]
    ends = [x for e in edges for x in e]                 # 各ノードが「次数の回数」だけ入っているリスト
    for new in range(m + 1, n):
        targets = set()
        while len(targets) < m:
            targets.add(rng.choice(ends))
        for t in sorted(targets):
            edges.append((t, new))
            ends.extend((t, new))
    return list(range(n)), _normalize(edges)


# ----------------------------------------------------------------------
# Mini：Notebook で使う小さなグラフ（手で計算して確かめられる大きさ）
# ----------------------------------------------------------------------
MINI_GRAPHS = {
    # 4 ノードの四角形（閉路）
    "square": (["A", "B", "C", "D"], [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]),
    # 2 つの島と孤立ノード G（非連結）
    "islands": (["A", "B", "C", "D", "E", "F", "G"],
                [("A", "B"), ("B", "C"), ("A", "C"), ("D", "E"), ("E", "F")]),
    # 2 つの三角形（A・B・C と E・F・G）を C -- D -- E の道でつなぎ、G に H をつないだグラフ
    "bridge": (["A", "B", "C", "D", "E", "F", "G", "H"],
               [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D"), ("D", "E"),
                ("E", "F"), ("E", "G"), ("F", "G"), ("G", "H")]),
}


def mini_graph(name):
    """Mini グラフの (nodes, edges) のコピーを返す"""
    nodes, edges = MINI_GRAPHS[name]
    return list(nodes), list(edges)


# ----------------------------------------------------------------------
# CSV の読み書き（Tiny・Small データ）
# ----------------------------------------------------------------------
def _convert(value):
    return int(value) if value.lstrip("-").isdigit() else value


def save_network(nodes, edges, folder, name):
    """(nodes, edges) を <name>_nodes.csv と <name>_edges.csv に保存する"""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / f"{name}_nodes.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["node_id"])
        writer.writerows([n] for n in nodes)
    with open(folder / f"{name}_edges.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["source", "target"])
        writer.writerows(edges)


def load_network(name, size="tiny"):
    """data/<size>/<name>_nodes.csv と _edges.csv を読み、(nodes, edges) を返す。
    ノード一覧のファイルがあるので、孤立ノード（エッジのないノード）も失われない。
    """
    folder = DATA_DIR / size
    nodes_path, edges_path = folder / f"{name}_nodes.csv", folder / f"{name}_edges.csv"
    if not nodes_path.exists() or not edges_path.exists():
        raise FileNotFoundError(f"データがありません: {nodes_path.name}・{edges_path.name}（list_networks('{size}') で一覧を確認）")
    with open(nodes_path, encoding="utf-8") as f:
        nodes = [_convert(row["node_id"]) for row in csv.DictReader(f)]
    with open(edges_path, encoding="utf-8") as f:
        edges = [(_convert(row["source"]), _convert(row["target"])) for row in csv.DictReader(f)]
    return nodes, edges


def list_networks(size="tiny"):
    """data/<size>/ にあるネットワークの名前の一覧"""
    return sorted(p.name[:-len("_nodes.csv")] for p in (DATA_DIR / size).glob("*_nodes.csv"))


def edge_stats(nodes, edges):
    """(nodes, edges) から、ノード数・エッジ数・平均次数・最大次数・孤立ノード数を数える（隣接リストは使わない）"""
    count = {v: 0 for v in nodes}
    for u, v in edges:
        count[u] += 1
        count[v] += 1
    n, m = len(nodes), len(edges)
    return {"nodes": n, "edges": m, "average_degree": 2 * m / n if n else 0.0,
            "max_degree": max(count.values(), default=0), "isolated": sum(1 for d in count.values() if d == 0)}


def describe(nodes, edges):
    """(nodes, edges) のノード数・エッジ数・平均次数を 1 行の文字列にする（隣接リストは使わない）"""
    n, m = len(nodes), len(edges)
    avg = 2 * m / n if n else 0.0
    return f"ノード数 {n}、エッジ数 {m}、平均次数 {avg:.2f}"
