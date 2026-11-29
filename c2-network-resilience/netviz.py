"""C-2：ネットワークと結果の可視化（【教員提供コード】このファイルは編集しなくてよい）

  layout_circle(nodes) / layout_grid(nodes, cols) / layout_spring(nodes, edges, seed)
        : ノードの座標 {ノード: (x, y)} を作る。**障害の前後で同じ座標を使う**（表示位置の変化と構造の変化を混同しないため）
  draw_graph(nodes, edges, pos, ...)  : ネットワークを描く（除去したノード・エッジ、グループ（連結成分など）の色分け）
  plot_curves(series, ...)            : 「除去率と最大連結成分」などの折れ線グラフ
  label(ja, en)                       : 日本語フォントがあれば日本語、なければ英語のラベルを返す

matplotlib がない環境では、図の代わりに文字で要約を表示する（エラーにはしない）。
大きなグラフ（MAX_DRAW_NODES を超える）は、force=True を付けない限り描かない。
"""

import math
import random

MAX_DRAW_NODES = 300
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*", "h", "<", ">", "p"]
_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860",
           "#DA8BC3", "#8C8C8C", "#CCB974", "#64B5CD", "#2F4B7C", "#A05195"]

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    HAS_MPL = True
except ImportError:          # matplotlib がなくても、文字の表示で進められる
    HAS_MPL = False

_JP_FONT = None
if HAS_MPL:
    _installed = {f.name for f in font_manager.fontManager.ttflist}
    for _name in ["Yu Gothic", "Meiryo", "MS Gothic", "BIZ UDGothic", "Noto Sans CJK JP",
                  "Noto Sans JP", "IPAexGothic", "IPAGothic", "Hiragino Sans", "TakaoGothic"]:
        if _name in _installed:
            _JP_FONT = _name
            matplotlib.rcParams["font.family"] = _name
            break


def label(ja, en):
    """日本語フォントがあれば ja、なければ en を返す（図の文字化けを防ぐ）"""
    return ja if _JP_FONT else en


# ----------------------------------------------------------------------
# 座標（レイアウト）
# ----------------------------------------------------------------------
def layout_circle(nodes):
    """ノードを円周上に等間隔で並べる"""
    n = max(len(nodes), 1)
    return {v: (math.cos(2 * math.pi * i / n + math.pi / 2), math.sin(2 * math.pi * i / n + math.pi / 2))
            for i, v in enumerate(nodes)}


def layout_grid(nodes, cols):
    """ノードを左上から行ごとに格子状に並べる（メッシュ型・格子グラフ用）"""
    return {v: (i % cols, -(i // cols)) for i, v in enumerate(nodes)}


def layout_spring(nodes, edges, seed=0, iterations=80):
    """ばねモデル（Fruchterman–Reingold 法の簡単な版）で、つながったノードが近くなるように並べる。
    seed を同じにすれば、毎回同じ座標になる。ノード数が数百を超えると時間がかかる。
    """
    rng = random.Random(seed)
    pos = {v: [rng.random(), rng.random()] for v in nodes}
    n = max(len(nodes), 1)
    k = 1 / math.sqrt(n)
    temperature = 0.1
    node_list = list(nodes)
    for _ in range(iterations):
        disp = {v: [0.0, 0.0] for v in node_list}
        for i, u in enumerate(node_list):
            for v in node_list[i + 1:]:
                dx, dy = pos[u][0] - pos[v][0], pos[u][1] - pos[v][1]
                d = max(math.hypot(dx, dy), 1e-4)
                f = k * k / d
                disp[u][0] += dx / d * f
                disp[u][1] += dy / d * f
                disp[v][0] -= dx / d * f
                disp[v][1] -= dy / d * f
        for u, v in edges:
            if u in pos and v in pos:
                dx, dy = pos[u][0] - pos[v][0], pos[u][1] - pos[v][1]
                d = max(math.hypot(dx, dy), 1e-4)
                f = d * d / k
                disp[u][0] -= dx / d * f
                disp[u][1] -= dy / d * f
                disp[v][0] += dx / d * f
                disp[v][1] += dy / d * f
        for v in node_list:
            d = max(math.hypot(*disp[v]), 1e-9)
            step = min(d, temperature)
            pos[v][0] += disp[v][0] / d * step
            pos[v][1] += disp[v][1] / d * step
        temperature *= 0.95
    return {v: (p[0], p[1]) for v, p in pos.items()}


# ----------------------------------------------------------------------
# 描画
# ----------------------------------------------------------------------
def draw_graph(nodes, edges, pos=None, title="", removed_nodes=(), removed_edges=(), groups=None,
               show_labels=True, ax=None, force=False):
    """ネットワークを描く。

    nodes, edges   : 描く（残っている）ノードとエッジ
    pos            : 座標（省略すると円周上）。障害の前後では、障害前に作った同じ pos を渡す
    removed_nodes  : 除去したノード（× 印・灰色で、元の位置に表示）
    removed_edges  : 除去したエッジ（灰色の点線で表示）
    groups         : ノードのグループのリスト（例：連結成分）。グループごとに色と形を変え、凡例にノード数を書く
    """
    nodes = list(nodes)
    if len(nodes) + len(removed_nodes) > MAX_DRAW_NODES and not force:
        print(f"[表示しない] ノード数 {len(nodes):,} は描画の上限 {MAX_DRAW_NODES} を超えています（force=True で描けます）。")
        return None
    if pos is None:
        pos = layout_circle(list(nodes) + [v for v in removed_nodes if v not in nodes])
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        print(f"  ノード {len(nodes)} 個、エッジ {len(edges)} 本、除去したノード {list(removed_nodes)}、除去したエッジ {list(removed_edges)}")
        return None
    own_figure = ax is None
    if own_figure:
        size = 4.5 if len(nodes) <= 30 else 6
        _, ax = plt.subplots(figsize=(size, size))
    for u, v in removed_edges:
        if u in pos and v in pos:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="#999999", linestyle=":", linewidth=1.2, zorder=1)
    for u, v in edges:
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="#555555", linewidth=1.0, zorder=1)
    marker_size = 260 if len(nodes) <= 30 else 40
    if groups:
        placed = set()
        for i, group in enumerate(groups):
            members = [v for v in group if v in pos]
            placed.update(members)
            ax.scatter([pos[v][0] for v in members], [pos[v][1] for v in members], s=marker_size,
                       c=_COLORS[i % len(_COLORS)], marker=_MARKERS[i % len(_MARKERS)], edgecolors="black",
                       zorder=2, label=f"{label('グループ', 'group')} {i + 1} (n={len(members)})")
        rest = [v for v in nodes if v not in placed]
        if rest:
            ax.scatter([pos[v][0] for v in rest], [pos[v][1] for v in rest], s=marker_size, c="white",
                       edgecolors="black", zorder=2)
        if len(groups) <= 12:
            ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=8)
    else:
        ax.scatter([pos[v][0] for v in nodes], [pos[v][1] for v in nodes], s=marker_size, c="#A6CEE3",
                   edgecolors="black", zorder=2)
    gone = [v for v in removed_nodes if v in pos]
    if gone:
        ax.scatter([pos[v][0] for v in gone], [pos[v][1] for v in gone], s=marker_size, c="#DDDDDD",
                   marker="X", edgecolors="#666666", zorder=2, label=label("除去したノード", "removed node"))
        ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), fontsize=8)
    if show_labels and len(nodes) + len(gone) <= 60:
        for v in list(nodes) + gone:
            ax.annotate(str(v), pos[v], ha="center", va="center", fontsize=8, zorder=3)
    ax.set_title(title)
    ax.set_aspect("equal")
    ax.axis("off")
    if own_figure:
        plt.show()
    return ax


def plot_curves(series, xlabel="", ylabel="", title="", ylim=(0, 1.05)):
    """折れ線グラフ。series = {"凡例の名前": (xのリスト, yのリスト), ...}。系列ごとに印の形も変える"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x:.2f}, {y:.3f})" for x, y in zip(xs, ys)))
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        ax.plot(xs, ys, marker=_MARKERS[i % len(_MARKERS)], color=_COLORS[i % len(_COLORS)], label=name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    if ylim:
        ax.set_ylim(*ylim)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax
