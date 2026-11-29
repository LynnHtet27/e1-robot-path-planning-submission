"""B-1：ルービックキューブのモデル（【教員提供コード】このファイルは編集しなくてよい）

■ 状態（state）の表し方
  キューブ表面のステッカーの色を、長さ 6 × N × N の**タプル**で表す。
  3×3×3 なら 54 個、2×2×2 なら 24 個の文字が並ぶ。
    例（3×3×3 の完成状態）: ('W', 'W', ..., 'R', 'R', ..., 'G', ...)
  タプルは変更できない（イミュータブル）ので、回転操作は**元の状態を変えずに新しいタプルを返す**。

  並び順は U, R, F, D, L, B 面の順。各面の中は、下の展開図で見たときの
  「左上から右へ、上の行から下の行へ」の順（読む順）。

              U
            L F R B
              D

  面の名前と完成状態の色（色の名前と面の名前の両方で確認できるようにしている）:
    U 上 (Up)    : W 白        D 下 (Down) : Y 黄
    F 前 (Front) : G 緑        B 後 (Back) : B 青
    R 右 (Right) : R 赤        L 左 (Left) : O 橙（オレンジ）
  ※ 文字 "B" は、面の名前では「後面 (Back)」、色では「青 (Blue)」。どちらの意味かに注意する。

■ 回転操作（標準的な表記法）
  U, D, L, R, F, B  : その面を、**その面の正面から見て時計回りに 90 度**回す
  U', D', ...       : 反時計回りに 90 度（逆回転。U' は U の逆操作）
  U2, D2, ...       : 180 度（U2 = U U。U2 の逆操作は U2 自身）
  回すのは外側の 1 層だけ（中央の層やキューブ全体の持ち替えは扱わない）。

■ 回転の作り方
  各ステッカーを「小さなキューブ（キュービー）の中心座標」と「ステッカーの向き（外向きの法線）」で表し、
  3 次元で実際に 90 度回転させて、どの位置に移るかを計算している（実物のキューブと同じ動き）。
  座標は x：右、y：上、z：前。N×N×N の各座標は -(N-1), -(N-3), ..., N-1（2 ずつ）。

■ 対応するサイズ
  3×3×3：この教材の中心。18 種類の操作（U, U', U2, ..., B2）を使う。
  2×2×2：探索の練習・比較用。固定されたセンターがないので、「左・下・後ろのコーナー（DBL）を動かさない」
          と決めて R, U, F 系の 9 種類の操作だけを使う（キューブ全体の向きの違いを別の状態として数えないため）。
  4×4×4 以上：外側の面の回転と表示だけ使える（内側の層の回転はない）。**4×4×4 のソルバーには使えない。**
"""

import random

FACES = "URFDLB"                          # 状態の中での面の順番
FACE_NAMES = {"U": "上 (Up)", "R": "右 (Right)", "F": "前 (Front)",
              "D": "下 (Down)", "L": "左 (Left)", "B": "後 (Back)"}
FACE_COLORS = {"U": "W", "R": "R", "F": "G", "D": "Y", "L": "O", "B": "B"}
COLOR_NAMES = {"W": "白", "R": "赤", "G": "緑", "Y": "黄", "O": "橙", "B": "青"}

MOVE_FACES = "UDLRFB"                     # 操作の面の順番（操作の一覧はこの順）
QUARTER_MOVES = tuple(f + s for f in MOVE_FACES for s in ("", "'"))           # 12 種類
ALL_MOVES = tuple(f + s for f in MOVE_FACES for s in ("", "'", "2"))           # 18 種類

# 操作の集合（探索で使ってよい操作）。どれも「1 回の操作 = コスト 1」と数える。
#   HTM（Half Turn Metric）   : 90 度回転も 180 度回転も 1 手
#   QTM（Quarter Turn Metric）: 90 度回転だけを 1 手（180 度は 90 度を 2 回）
MOVE_SETS = {
    "3x3x3-HTM": ALL_MOVES,
    "3x3x3-QTM": QUARTER_MOVES,
    "2x2x2-HTM": ("R", "R'", "R2", "U", "U'", "U2", "F", "F'", "F2"),
    "2x2x2-QTM": ("R", "R'", "U", "U'", "F", "F'"),
}
DEFAULT_MOVE_SET = {3: "3x3x3-HTM", 2: "2x2x2-HTM"}

_FACE_NORMALS = {"U": (0, 1, 0), "D": (0, -1, 0), "R": (1, 0, 0),
                 "L": (-1, 0, 0), "F": (0, 0, 1), "B": (0, 0, -1)}
_cache = {}                               # N → (ステッカー一覧, 各操作の移動表)


# ----------------------------------------------------------------------
# 内部の計算（読まなくてもよい）
# ----------------------------------------------------------------------
def _face_positions(face, n):
    """面 face のステッカーのキュービー座標を、展開図の読む順に返す"""
    m = n - 1
    c = [2 * i - m for i in range(n)]     # 左から右・後ろから前・下から上の座標
    cells = []
    for r in range(n):
        for k in range(n):
            top = c[n - 1 - r]            # 上の行ほど y が大きい
            if face == "U":
                cells.append((c[k], m, c[r]))
            elif face == "D":
                cells.append((c[k], -m, c[n - 1 - r]))
            elif face == "F":
                cells.append((c[k], top, m))
            elif face == "B":
                cells.append((c[n - 1 - k], top, -m))
            elif face == "R":
                cells.append((m, top, c[n - 1 - k]))
            else:  # "L"
                cells.append((-m, top, c[k]))
    return cells


def _rotate_clockwise(v, axis):
    """ベクトル v を、axis の方向（外側）から見て時計回りに 90 度回す。
    ロドリゲスの回転公式に θ = -90° を代入した式：v' = (axis·v) axis − axis × v
    """
    cross = (axis[1] * v[2] - axis[2] * v[1],
             axis[2] * v[0] - axis[0] * v[2],
             axis[0] * v[1] - axis[1] * v[0])
    dot = axis[0] * v[0] + axis[1] * v[1] + axis[2] * v[2]
    return tuple(dot * axis[i] - cross[i] for i in range(3))


def _tables(n):
    """N×N×N のステッカー一覧と、18 種類の操作の移動表を作る（1 回だけ作って再利用する）"""
    if n not in _cache:
        stickers = [(pos, _FACE_NORMALS[f]) for f in FACES for pos in _face_positions(f, n)]
        index = {s: i for i, s in enumerate(stickers)}
        tables = {}
        for face in MOVE_FACES:
            axis = _FACE_NORMALS[face]
            quarter = list(range(len(stickers)))   # 回転後の位置 j のステッカーは、回転前の位置 quarter[j] にあった
            for i, (pos, normal) in enumerate(stickers):
                if sum(p * a for p, a in zip(pos, axis)) == n - 1:     # 回す面の外側 1 層だけが動く
                    moved = (_rotate_clockwise(pos, axis), _rotate_clockwise(normal, axis))
                    quarter[index[moved]] = i
            table = list(range(len(stickers)))
            for suffix in ("", "2", "'"):           # 1 回、2 回、3 回（= 逆回転）
                table = [table[k] for k in quarter]
                tables[face + suffix] = tuple(table)
        _cache[n] = (stickers, tables)
    return _cache[n]


# ----------------------------------------------------------------------
# 状態
# ----------------------------------------------------------------------
def solved_state(n=3):
    """N×N×N の完成状態（タプル）を返す。既定は 3×3×3。"""
    if not isinstance(n, int) or n < 2:
        raise ValueError(f"キューブのサイズ n は 2 以上の整数にしてください: {n!r}")
    return tuple(FACE_COLORS[f] for f in FACES for _ in range(n * n))


def labeled_state(n=3):
    """各ステッカーに「面の名前 + 番号」の名札を付けた状態を返す（ステッカーの移動を追うため）。
    3×3×3 なら ('U1', 'U2', ..., 'U9', 'R1', ..., 'B9')。番号は面の中の読む順（1 から）。
    """
    solved_state(n)
    return tuple(f"{f}{k + 1}" for f in FACES for k in range(n * n))


def cube_size(state):
    """状態の長さから、キューブのサイズ N を返す（54 → 3、24 → 2）"""
    length = len(state)
    n = 2
    while 6 * n * n < length:
        n += 1
    if 6 * n * n != length:
        raise ValueError(f"状態の長さ {length} は 6 × N × N になっていません")
    return n


def face_stickers(state, face):
    """面 face（"U" など）のステッカーを、読む順のリストで返す"""
    if face not in FACES:
        raise ValueError(f"面の名前は {', '.join(FACES)} のどれかです: {face!r}")
    n = cube_size(state)
    k = FACES.index(face) * n * n
    return list(state[k:k + n * n])


def face_rows(state, face):
    """面 face のステッカーを、行ごとのリスト（二次元リスト）で返す"""
    n = cube_size(state)
    stickers = face_stickers(state, face)
    return [stickers[r * n:(r + 1) * n] for r in range(n)]


def sticker_index(face, row, col, n=3):
    """面 face の row 行 col 列（0 から数える）のステッカーが、状態の何番目にあるかを返す"""
    if face not in FACES or not (0 <= row < n and 0 <= col < n):
        raise ValueError(f"位置が正しくありません: face={face!r}, row={row}, col={col}, n={n}")
    return FACES.index(face) * n * n + row * n + col


# ----------------------------------------------------------------------
# 回転操作
# ----------------------------------------------------------------------
def _normalize(move):
    if not isinstance(move, str):
        raise ValueError(f"操作は文字列で指定してください（例: \"R\", \"U'\", \"F2\"）: {move!r}")
    move = move.strip().replace("’", "'").replace("′", "'")    # 全角に近い記号も ' として受け付ける
    if move not in ALL_MOVES:
        raise ValueError(f"知らない操作です: {move!r}（使える操作: {' '.join(ALL_MOVES)}）")
    return move


def parse_moves(moves):
    """"R U' F2" のような空白区切りの文字列（またはリスト）を、操作のリストにする。
    知らない操作があれば ValueError。
    """
    if isinstance(moves, str):
        moves = moves.split()
    return [_normalize(m) for m in moves]


def apply_move(state, move):
    """状態 state に操作 move（例: "R", "U'", "F2"）を 1 回適用した**新しい状態**を返す。
    state は変更しない（タプルなので変更できない。リストを渡しても変更しない）。
    """
    move = _normalize(move)
    table = _tables(cube_size(state))[1][move]
    return tuple(state[k] for k in table)


def apply_moves(state, moves):
    """操作の列（"R U F'" のような文字列、またはリスト）を順に適用した新しい状態を返す"""
    state = tuple(state)
    for move in parse_moves(moves):
        state = apply_move(state, move)
    return state


def inverse_move(move):
    """1 つの操作の逆操作を返す（R ↔ R'、R2 は R2 のまま）"""
    move = _normalize(move)
    if move.endswith("'"):
        return move[0]
    if move.endswith("2"):
        return move
    return move + "'"


def inverse_moves(moves):
    """操作の列の逆操作列を返す（逆の順番にして、それぞれを逆操作にする）。
    例: "R U F'" → ["F", "U'", "R'"]
    """
    return [inverse_move(m) for m in reversed(parse_moves(moves))]


def move_face(move):
    """操作が回す面の名前を返す（"U'" → "U"）"""
    return _normalize(move)[0]


def default_moves(n=3):
    """サイズ n で標準として使う操作の集合（3×3×3：18 種類、2×2×2：9 種類）"""
    if n not in DEFAULT_MOVE_SET:
        raise ValueError("探索用の操作の集合は 2×2×2 と 3×3×3 にだけ用意しています")
    return MOVE_SETS[DEFAULT_MOVE_SET[n]]


# ----------------------------------------------------------------------
# スクランブル
# ----------------------------------------------------------------------
def random_scramble(length, seed=None, moves=None, n=3):
    """ランダムなスクランブル（操作のリスト）を作る。

    - seed を指定すると、毎回同じスクランブルになる（実験の再現のため、seed を記録すること）。
    - 同じ面を続けて回す操作（例: R R'）は選ばない。それでも「スクランブルの手数」と
      「完成状態までの最短手数」は一致するとは限らない（もっと短い手順で戻せることがある）。
    """
    if not isinstance(length, int) or length < 0:
        raise ValueError(f"length は 0 以上の整数にしてください: {length!r}")
    moves = tuple(parse_moves(moves)) if moves is not None else default_moves(n)
    if length > 1 and len({m[0] for m in moves}) < 2:
        raise ValueError("同じ面を続けて回さないため、2 つ以上の面の操作が必要です")
    rng = random.Random(seed)
    result = []
    while len(result) < length:
        move = rng.choice(moves)
        if result and move[0] == result[-1][0]:
            continue
        result.append(move)
    return result


def scramble(moves, n=3):
    """完成状態に操作の列 moves を適用した状態を返す（= スクランブルされた状態）"""
    return apply_moves(solved_state(n), moves)
