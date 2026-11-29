"""B-1：キューブの表示（【教員提供コード】このファイルは編集しなくてよい）

- print_cube(state)        : 展開図を文字で表示する（必ず使える。色の頭文字または名札で表示）
- show_cube(state)         : Notebook の中で、色付きのマスで表示する（文字も一緒に表示する）
                             Notebook 以外では print_cube と同じ文字の表示になる
- show_moves(state, moves) : 操作を 1 手ずつ適用しながら、途中の状態を表示する
- legend()                 : 色と面の対応表

展開図の並び:
              U
            L F R B
              D
"""

import html

import cube

_HTML_COLORS = {"W": "#ffffff", "Y": "#ffd500", "G": "#009b48",
                "B": "#0046ad", "R": "#b71234", "O": "#ff5800"}
_DARK = {"G", "B", "R"}                   # 文字を白にする色


def _color_of(sticker):
    """ステッカーの色の頭文字を返す（名札 "F3" なら、その面の完成状態の色）"""
    if sticker in _HTML_COLORS:
        return sticker
    if isinstance(sticker, str) and sticker[:1] in cube.FACE_COLORS:
        return cube.FACE_COLORS[sticker[0]]
    return None


def net_lines(state):
    """展開図の文字列を、1 行ずつのリストで返す"""
    n = cube.cube_size(state)
    width = max(len(str(s)) for s in state)

    def row(face, r):
        return " ".join(str(s).ljust(width) for s in cube.face_rows(state, face)[r])

    pad = " " * (len(row("L", 0)) + 2)
    lines = [pad + row("U", r) for r in range(n)]
    lines += ["  ".join(row(f, r) for f in "LFRB") for r in range(n)]
    lines += [pad + row("D", r) for r in range(n)]
    return [line.rstrip() for line in lines]


def format_cube(state):
    """展開図の文字列を返す"""
    return "\n".join(net_lines(state))


def print_cube(state, title=None):
    """展開図を文字で表示する"""
    if title:
        print(title)
    print(format_cube(state))


def legend():
    """色と面の対応を表示する"""
    for face in cube.FACES:
        color = cube.FACE_COLORS[face]
        print(f"  {face} 面 {cube.FACE_NAMES[face]:<10} 完成状態の色: {color}（{cube.COLOR_NAMES[color]}）")
    print("  ※ 文字 B は、面の名前では「後面」、色では「青」です。")


def cube_html(state, cell=22):
    """展開図を HTML の文字列にする（色付きのマスに文字も書く）"""
    n = cube.cube_size(state)
    font = 9 if max(len(str(s)) for s in state) > 1 else 11

    def face_html(face):
        cells = []
        for value in cube.face_stickers(state, face):
            color = _color_of(value)
            bg = _HTML_COLORS.get(color, "#cccccc")
            fg = "#ffffff" if color in _DARK else "#000000"
            cells.append(f'<div style="width:{cell}px;height:{cell}px;background:{bg};color:{fg};'
                         f'border:1px solid #333;font:{font}px monospace;display:flex;'
                         f'align-items:center;justify-content:center">{html.escape(str(value))}</div>')
        return (f'<div title="{face}" style="display:grid;grid-template-columns:repeat({n},{cell}px);'
                f'gap:1px">{"".join(cells)}</div>')

    blank = '<div></div>'
    grid = [blank, face_html("U"), blank, blank,
            face_html("L"), face_html("F"), face_html("R"), face_html("B"),
            blank, face_html("D"), blank, blank]
    return ('<div style="display:grid;grid-template-columns:repeat(4,max-content);gap:4px;'
            f'background:#f4f4f4;padding:6px;width:max-content">{"".join(grid)}</div>')


def show_cube(state, title=None):
    """Notebook では色付きの展開図、それ以外では文字の展開図を表示する"""
    try:
        from IPython import get_ipython
        from IPython.display import HTML, display
        in_notebook = get_ipython() is not None and "IPKernelApp" in get_ipython().config
    except ImportError:
        in_notebook = False
    if not in_notebook:
        print_cube(state, title)
        return
    header = f"<b>{html.escape(title)}</b>" if title else ""
    display(HTML(header + cube_html(state)))


def show_moves(state, moves, color=False):
    """操作を 1 手ずつ適用しながら、途中の状態を表示する。最後の状態を返す。"""
    moves = cube.parse_moves(moves)
    shown = show_cube if color else print_cube
    shown(state, "開始")
    for i, move in enumerate(moves, start=1):
        state = cube.apply_move(state, move)
        print()
        shown(state, f"{i} 手目: {move}")
    return state
