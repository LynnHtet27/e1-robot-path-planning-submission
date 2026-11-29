"""B-1：探索アルゴリズム（【学生実装課題】このファイルを編集する）

TODO の関数を、上から順に実装してください。各関数の説明（docstring）が仕様です。
実装したら、Notebook の【動作確認】セル、または次のコマンドで確かめます。
    python -m unittest tests.test_search -v

  Level 1（必須）
    B1-L1-1  is_solved(state)                    完成状態の判定
    B1-L1-2  state_key(state)                    状態キー（set・dict のキー）
    B1-L1-3  successors(state, moves)            探索候補（次の状態）の生成
    B1-L1-4a reconstruct_path(parent, goal_key)  探索経路の復元
    B1-L1-4b bfs(start, ...)                     幅優先探索（BFS）
  Level 2
    B1-L2-1  depth_limited_dfs(start, ...)       深さ制限付き深さ優先探索（DFS）  … 必須
    B1-L2-2  bidirectional_bfs(start, ...)       双方向 BFS                        … 選択
    B1-L2-3  count_states_by_depth(start, ...)   深さごとの状態数                  … 必須

使ってよいもの：Python の標準ライブラリ、cube.py、search_common.py。
cube.py の関数は「状態を変更せずに新しい状態を返す」ので、そのまま使ってかまいません。
"""

from collections import deque          # BFS のキューに使う（popleft() で先頭を取り出す）

import cube
from search_common import (DEFAULT_MAX_DEPTH, DEFAULT_MAX_NODES, DEFAULT_TIMEOUT, DEPTH_LIMIT,
                           NOT_FOUND, SOLVED, SearchMonitor, check_limits)


# ======================================================================
# Level 1
# ======================================================================
def is_solved(state):
    """B1-L1-1：完成状態かどうかを判定する

    入力: state … キューブの状態（タプルまたはリスト。2×2×2 でも 3×3×3 でもよい）
    出力: True（6 つの面がすべて、それぞれ 1 色だけ）/ False
    例:   is_solved(cube.solved_state())          → True
          is_solved(cube.scramble("R"))           → False
    条件: state を変更しない。cube.face_stickers(state, face) が使える。
    """
    # TODO：6 つの面（cube.FACES）について、その面のステッカーが 1 色だけかを調べる
    raise NotImplementedError("学生実装課題")


def state_key(state):
    """B1-L1-2：状態を、set や dict のキーにできる形（状態キー）に変換する

    入力: state … キューブの状態（タプルまたはリスト。各ステッカーは 1 文字の色）
    出力: ハッシュ可能な値（同じ状態なら同じキー、違う状態なら違うキー）
    例:   state_key(cube.scramble("R R")) == state_key(cube.scramble("R2"))   → True
          state_key(list(cube.solved_state())) == state_key(cube.solved_state()) → True
    条件: リスト（list）は set に入れられない（ハッシュ可能でない）。リストで渡されても動くようにする。
    """
    # TODO：タプルにする、または 1 つの文字列にまとめる
    raise NotImplementedError("学生実装課題")


def successors(state, moves):
    """B1-L1-3：1 回の操作で移れる次の状態（探索候補）を生成する

    入力: state … キューブの状態
          moves … 使ってよい操作のリスト（例: cube.default_moves(3) の 18 種類）
    出力: (操作, 次の状態) のタプルのリスト。moves と同じ順番。
    例:   successors(cube.solved_state(), ["R", "U"])
            → [("R", Rを回した状態), ("U", Uを回した状態)]
    条件: state を変更しない。
    """
    # TODO：moves の操作を 1 つずつ cube.apply_move で適用する
    raise NotImplementedError("学生実装課題")


def reconstruct_path(parent, goal_key):
    """B1-L1-4a：探索経路（開始状態から goal_key までの操作の列）を復元する

    入力: parent   … dict。parent[キー] = (1 つ前の状態のキー, そこで使った操作)。
                     開始状態だけは parent[開始状態のキー] = None。
          goal_key … たどり始める状態のキー
    出力: 操作のリスト（開始状態 → goal_key の順）
    例:   parent = {"S": None, "A": ("S", "R"), "B": ("A", "U")}
          reconstruct_path(parent, "B") → ["R", "U"]
          reconstruct_path(parent, "S") → []
    条件: parent を変更しない。
    """
    # TODO：goal_key から parent をさかのぼり、最後に順番を直す
    raise NotImplementedError("学生実装課題")


def bfs(start, moves=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
        timeout_seconds=DEFAULT_TIMEOUT):
    """B1-L1-4b：幅優先探索（BFS）で、start から完成状態までの最短の操作列を探す

    入力: start           … 開始状態（スクランブルされた状態。スクランブルの操作列ではない）
          moves           … 使ってよい操作のリスト。None なら cube.default_moves(cube.cube_size(start))
          max_depth       … 深さ制限（これより長い操作列は探さない）
          max_nodes       … 生成状態数の上限
          timeout_seconds … 時間の上限（秒）
    出力: SearchResult（search_common.py）… monitor.finish(...) の戻り値をそのまま返す

    手順と数え方（テストはこの数え方で確かめる）:
      1. check_limits(max_depth, max_nodes, timeout_seconds) で制限を確かめる。
         monitor = SearchMonitor("BFS", max_nodes, timeout_seconds) を作る。
      2. start が完成状態なら、monitor.finish(SOLVED, [], visited=1) を返す。
      3. キュー（collections.deque）に (start, 0) を入れる。0 は深さ（開始状態からの手数）。
         parent に開始状態を記録する（parent[state_key(start)] = None）。
      4. キューが空になるまで、次をくり返す。
         a. reason = monitor.stop_reason() が None でなければ、monitor.finish(reason, visited=len(parent)) を返す。
         b. キューの**先頭**から (state, depth) を取り出す（FIFO）。
         c. depth が max_depth に達していたら、展開しない（深さ制限にかかったことを覚えておく）。
         d. monitor.on_expand(depth)。successors で次の状態を作り、1 つ作るごとに monitor.on_generate()。
            - parent にすでにある状態は、monitor.on_duplicate() を呼んで飛ばす。
            - 新しい状態は parent に記録し、完成状態なら、経路を復元して
              monitor.finish(SOLVED, 経路, visited=len(parent)) を返す（生成したときに判定する）。
            - 完成状態でなければ、(次の状態, depth + 1) をキューの末尾に入れる。
         e. 展開が終わったら monitor.on_frontier(len(キュー))。
      5. キューが空になったら、深さ制限にかかったことがあれば DEPTH_LIMIT、なければ NOT_FOUND で
         monitor.finish(..., visited=len(parent)) を返す。
    """
    # TODO：上の手順のとおりに実装する
    raise NotImplementedError("学生実装課題")


# ======================================================================
# Level 2
# ======================================================================
def depth_limited_dfs(start, moves=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
                      timeout_seconds=DEFAULT_TIMEOUT):
    """B1-L2-1（必須）：深さ制限付き深さ優先探索（DFS）で、完成状態までの操作列を探す

    入力・出力: bfs と同じ（monitor の名前は "DFS"）。見つかる解は**最短とは限らない**。
    手順と数え方:
      - スタック（Python のリスト。append で積み、pop で**最後**から取り出す。LIFO）に
        (状態, 深さ, そこまでの操作のリスト) を入れて探索する。
      - 訪問済みの管理には best_depth（dict：状態キー → その状態に到達した**最も浅い深さ**）を使う。
        生成した状態がすでに best_depth にあり、その深さが今の深さ以下なら、on_duplicate() を呼んで飛ばす。
        **今より深い深さで記録されている場合は、飛ばさずに記録を更新して、もう一度調べる。**
        （単純な visited の set で一度見た状態をすべて飛ばすと、浅い経路から来たときに調べ直せず、
          深さ制限の中にある解を見落とすことがある。）
      - 開始状態の扱い、制限の確かめ方、on_expand・on_generate・on_frontier の呼び方、
        完成状態の判定（生成したときに判定する）、終わったときの status は bfs と同じ。
        visited には len(best_depth) を渡す。
    """
    # TODO
    raise NotImplementedError("学生実装課題")


def bidirectional_bfs(start, moves=None, max_depth=8, max_nodes=DEFAULT_MAX_NODES,
                      timeout_seconds=DEFAULT_TIMEOUT):
    """B1-L2-2（選択）：双方向 BFS（開始状態側と完成状態側の両方から探索する）

    入力・出力: bfs と同じ（monitor の名前は "BiBFS"）。max_depth は解の長さの上限。
    条件:
      - moves のどの操作についても、その逆操作が moves に含まれていること（含まれていなければ ValueError）。
        このとき、完成状態側の探索でも successors(state, moves) が使える。
        完成状態側で操作 m を使って state → child に進んだときは、child から state へは逆操作
        cube.inverse_move(m) で戻れる。
      - 両側の parent（dict）を別々に持つ。探索は**1 層（同じ深さの状態すべて）ずつ**進め、
        探索候補が少ない側を先に広げる。
      - 生成した状態が反対側の parent にあれば、両側の探索がつながった（出会った）。
        **その層を最後まで調べて**、つながった経路のうち最も短いものを選ぶ（最短性を保つため）。
      - 解の操作列 = 開始状態からつながった状態までの操作 + つながった状態から完成状態までの逆操作。
      - 両側の深さの合計が max_depth に達したら DEPTH_LIMIT、どちらかの候補が空になったら NOT_FOUND。
      - visited には 両側の parent の大きさの合計を渡す。展開・生成・重複の数え方は bfs と同じ。
    """
    # TODO
    raise NotImplementedError("学生実装課題")


def count_states_by_depth(start, moves=None, max_depth=3, max_nodes=DEFAULT_MAX_NODES):
    """B1-L2-3（必須）：開始状態から、ちょうど d 手（最短）で到達できる状態の数を、深さごとに数える

    入力: start … 開始状態  moves … 操作のリスト（None なら cube.default_moves）
          max_depth … 何手まで数えるか  max_nodes … 記録する状態の数の上限
    出力: リスト counts。counts[d] = 最短 d 手で到達できる、互いに異なる状態の数（d = 0, 1, ..., max_depth）
    例:   count_states_by_depth(cube.solved_state(), max_depth=2) → [1, 18, 243]
          （3×3×3、18 種類の操作。探索木のノード数 1, 18, 18×18 = 324 とは一致しない）
    条件: 1 層ずつ数える。記録した状態の数が max_nodes を超えたら、その層は途中なので数に入れず、
          それまでに数え終わった層だけのリスト（max_depth + 1 より短い）を返す。
          途中で新しい状態がなくなったら、その後の層は 0 とする。
    """
    # TODO
    raise NotImplementedError("学生実装課題")
