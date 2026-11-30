"""A-1：探索の様子と結果の表示（【教員提供コード】このファイルは編集しなくてよい）

  show_range_steps(a, key, steps) : 二分探索の探索範囲の変化を表示する。steps は (pl, pc, pr) の組のリスト（**手で書いた値**を渡す）
  show_checked(a, count, found)   : 線形探索で先頭から count 個を調べた様子を表示する（count は自分の関数の探索回数）
  plot_curves(series, ...)        : 折れ線グラフ（logx・logy で対数軸）。y が None の点は描かない
  label(ja, en)                   : 日本語フォントがあれば日本語、なければ英語のラベル
このファイルには探索アルゴリズムそのものは書いていない（探索は学生が Notebook で実装する）。
"""

try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    HAS_MPL = True
except ImportError:
    HAS_MPL = False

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
    return ja if _JP_FONT else en


def _row(a, width):
    return " ".join(str(x).rjust(width) for x in a)


def show_range_steps(a, key, steps):
    """探索範囲 [pl, pr] と中央 pc の変化を、配列の下に記号で表示する（steps は手で書いた (pl, pc, pr) のリスト）"""
    width = max([len(str(x)) for x in a] + [len(str(len(a) - 1))]) if a else 1
    print("添字 " + _row(range(len(a)), width))
    print("値   " + _row(a, width))
    for k, (pl, pc, pr) in enumerate(steps, start=1):
        marks = []
        for i in range(len(a)):
            if i == pc:
                mark = "*"
            elif pl <= i <= pr:
                mark = "="
            else:
                mark = " "
            marks.append(mark.rjust(width))
        print(f"{k:>2}回 " + " ".join(marks) + f"   pl={pl} pc={pc} pr={pr}  a[pc]={a[pc]} と {key} を比べる")
    print("（= は探索範囲、* は調べる中央の要素）")


def show_checked(a, count, found):
    """線形探索で先頭から count 個を調べた様子（調べた要素に ^ を付ける）"""
    width = max(len(str(x)) for x in a) if a else 1
    print("    " + _row(a, width))
    print("    " + " ".join(("^" if i < count else " ").rjust(width) for i in range(len(a))))
    print(f"（^ は調べた要素）探索回数 {count}、" + ("見つかった" if found else "見つからなかった"))


def plot_curves(series, xlabel="", ylabel="", title="", logx=False, logy=False):
    """series = {"凡例": (x のリスト, y のリスト)}。理論値は凡例に「理論」と書いて、実測と区別する"""
    if not series:
        print("（描く結果がありません）")
        return None
    if not HAS_MPL:
        print(f"[図なし] matplotlib がないため、文字で表示します：{title}")
        for name, (xs, ys) in series.items():
            print(f"  {name}: " + ", ".join(f"({x}, {y if y is None else round(y, 6)})" for x, y in zip(xs, ys)))
        return None
    _, ax = plt.subplots(figsize=(6, 4))
    for i, (name, (xs, ys)) in enumerate(series.items()):
        pts = [(x, y) for x, y in zip(xs, ys) if y is not None]
        style = "--" if "理論" in name or "theory" in name else "-"
        ax.plot([p[0] for p in pts], [p[1] for p in pts], style, marker=_MARKERS[i % len(_MARKERS)],
                color=_COLORS[i % len(_COLORS)], label=name)
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    plt.show()
    return ax
