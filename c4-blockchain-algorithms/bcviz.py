"""C-4：チェーンと結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_chain(chain, invalid=(), length=10) : チェーンを文字で表示する（必ず使える）。invalid の位置に「✗ 不整合」を付ける
  draw_chain(chain, invalid=(), title="")  : ブロックの連結図（matplotlib があるとき。なければ show_chain と同じ）
  plot_curves(series, ..., logy=False)     : 折れ線グラフ（難易度と試行回数など）。logy=True で縦軸を対数にする
  label(ja, en)                            : 日本語フォントがあれば日本語、なければ英語のラベル

ハッシュ値は表示のために先頭だけを見せるが、検証にはいつも完全な 64 文字を使うこと。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch
    HAS_MPL = True
except ImportError:          # matplotlib がなくても、文字の表示で進められる
    HAS_MPL = False

import bcdata

MAX_DRAW_BLOCKS = 12
_MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3", "#937860", "#DA8BC3", "#8C8C8C"]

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


def _get(block, key):
    return block.get(key, "（なし）") if isinstance(block, dict) else "（ブロックではない）"


def show_chain(chain, invalid=(), length=10):
    """チェーンを 1 ブロックずつ文字で表示する。invalid（位置のリスト）のブロックに印を付ける"""
    if not chain:
        print("（空のチェーン）")
        return
    invalid = set(invalid)
    for i, block in enumerate(chain):
        mark = "  ✗ 不整合" if i in invalid else ""
        txs = _get(block, "transactions")
        n_tx = len(txs) if isinstance(txs, list) else txs
        print(f"[{i}] index={_get(block, 'index')}  取引 {n_tx} 件  nonce={_get(block, 'nonce')}  "
              f"difficulty={_get(block, 'difficulty')}{mark}")
        print(f"     previous_hash={bcdata.short(_get(block, 'previous_hash'), length)}  "
              f"hash={bcdata.short(_get(block, 'hash'), length)}")
        if i + 1 < len(chain):
            nxt = chain[i + 1]
            linked = isinstance(nxt, dict) and isinstance(block, dict) and nxt.get("previous_hash") == block.get("hash")
            print("        │" + ("" if linked else "  ← つながっていない（次の previous_hash ≠ この hash）"))


def draw_chain(chain, invalid=(), title=""):
    """ブロックを左から右に並べた連結図。不整合のブロックは赤い枠・✗ 印で表示する（色だけに頼らない）"""
    if not HAS_MPL or not chain or len(chain) > MAX_DRAW_BLOCKS:
        if HAS_MPL and len(chain) > MAX_DRAW_BLOCKS:
            print(f"[表示しない] {len(chain)} ブロックは図の上限 {MAX_DRAW_BLOCKS} を超えています。文字で表示します。")
        elif not HAS_MPL:
            print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        show_chain(chain, invalid)
        return None
    invalid = set(invalid)
    fig, ax = plt.subplots(figsize=(2.3 * len(chain) + 0.5, 2.6))
    for i, block in enumerate(chain):
        bad = i in invalid
        x = i * 2.3
        ax.add_patch(FancyBboxPatch((x, 0), 1.8, 1.6, boxstyle="round,pad=0.05",
                                    facecolor="#FCE4E4" if bad else "#E8F1FB",
                                    edgecolor="#C44E52" if bad else "#4C72B0", linewidth=2.5 if bad else 1.2,
                                    linestyle="--" if bad else "-"))
        txs = _get(block, "transactions")
        text = (f"{'✗ ' if bad else ''}#{_get(block, 'index')}\n"
                f"tx: {len(txs) if isinstance(txs, list) else '?'}  nonce: {_get(block, 'nonce')}\n"
                f"prev: {bcdata.short(_get(block, 'previous_hash'), 6)}\nhash: {bcdata.short(_get(block, 'hash'), 6)}")
        ax.text(x + 0.9, 0.8, text, ha="center", va="center", fontsize=8, family="monospace")
        if i + 1 < len(chain):
            nxt = chain[i + 1]
            linked = isinstance(nxt, dict) and isinstance(block, dict) and nxt.get("previous_hash") == block.get("hash")
            ax.annotate("", xy=(x + 2.3, 0.8), xytext=(x + 1.85, 0.8),
                        arrowprops={"arrowstyle": "->", "color": "#333333" if linked else "#C44E52",
                                    "linestyle": "-" if linked else ":"})
    ax.set_xlim(-0.2, 2.3 * len(chain))
    ax.set_ylim(-0.2, 1.9)
    ax.axis("off")
    ax.set_title(title + (label("（✗・赤い点線＝不整合）", " (x / dashed = invalid)") if invalid else ""))
    plt.show()
    return ax


def plot_curves(series, xlabel="", ylabel="", title="", logy=False):
    """折れ線グラフ。series = {"凡例": (x のリスト, y のリスト)}。系列ごとに印の形も変える。y が None の点は描かない"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 4)})" for x, y in zip(xs, ys)))
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=_MARKERS[i % len(_MARKERS)],
                color=_COLORS[i % len(_COLORS)], label=name)
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax
