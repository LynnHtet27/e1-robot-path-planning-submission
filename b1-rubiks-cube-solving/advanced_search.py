"""B-1：Level 3 発展課題（選択）のひな形【学生実装課題：Level 3】

Level 1・2 を終えたチームが、興味に合わせて 1 つ以上を選んで取り組みます（すべてを実装する必要はありません）。
完成コードは用意していません。課題の説明・評価方法は TASKS.md と Notebook 第9章にあります。
比べるときは、Level 1・2 と同じ SearchResult（search_common.py）を返すと、benchmark.run_benchmark で比較できます。

  L3-1 iterative_deepening_dfs : 反復深化 DFS（max_depth を 0, 1, 2, ... と増やしながら DFS をくり返す）
  L3-2 misplaced_stickers      : 位置が違うステッカーの数（そのままでは最短解を保証するヒューリスティックではない）
  L3-3 admissible_heuristic    : 許容的（実際の残り手数を超えない）なヒューリスティック
  L3-4 a_star                  : A* 探索（heapq を使う）
  L3-5 ida_star                : IDA*（反復深化 A*）
  L3-6 pruned_successors       : 無駄な操作の枝刈り（同じ面を続けて回さない、など）
  L3-7 RingBufferQueue         : リングバッファーによるキューを自分で作り、BFS で使う
"""

import cube  # noqa: F401  （実装で使う）
from search_common import DEFAULT_MAX_DEPTH, DEFAULT_MAX_NODES, DEFAULT_TIMEOUT


def iterative_deepening_dfs(start, moves=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
                            timeout_seconds=DEFAULT_TIMEOUT):
    """L3-1：反復深化 DFS（IDDFS）。深さ制限 0, 1, ..., max_depth の DFS を順に行う。
    - 最初に見つかる解は最短になる（なぜか説明する）。
    - 浅い部分を何度も調べ直すが、メモリは DFS 程度で済む。BFS と時間・メモリを比べる。
    """
    raise NotImplementedError("学生実装課題（Level 3）")


def misplaced_stickers(state):
    """L3-2：完成状態と色が違うステッカーの数を返す。
    注意：1 回の操作で最大 20 枚（3×3×3）の位置が変わるので、この数をそのまま「残り手数」として使うと、
    実際の残り手数より大きくなる（許容的でない）ことがある。A* で使うと最短解を保証できない。
    """
    raise NotImplementedError("学生実装課題（Level 3）")


def admissible_heuristic(state):
    """L3-3：実際の残り手数を**決して超えない**見積もり h(n) を返す。
    例：「1 回の操作で正しい位置に戻せるステッカーの数の上限」で割って切り上げる、
        コーナーだけ・エッジだけを考えた小さな問題の最短手数を使う（パターンデータベース）など。
    許容的であることを、理由（証明）と実験（BFS の最短手数と比べる）の両方で確かめること。
    """
    raise NotImplementedError("学生実装課題（Level 3）")


def a_star(start, moves=None, heuristic=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
           timeout_seconds=DEFAULT_TIMEOUT):
    """L3-4：A* 探索。f(n) = g(n) + h(n) が小さい状態から展開する（heapq モジュール）。
    h(n) が常に 0 なら BFS と同じ手数の解になることを確かめる。
    """
    raise NotImplementedError("学生実装課題（Level 3）")


def ida_star(start, moves=None, heuristic=None, max_depth=DEFAULT_MAX_DEPTH, max_nodes=DEFAULT_MAX_NODES,
             timeout_seconds=DEFAULT_TIMEOUT):
    """L3-5：IDA*。f のしきい値を増やしながら、再帰の DFS で探索する（しきい値を超えた枝は打ち切る）。"""
    raise NotImplementedError("学生実装課題（Level 3）")


def pruned_successors(state, moves, last_move=None):
    """L3-6：直前の操作 last_move を考えて、無駄な操作を除いた (操作, 次の状態) のリストを返す。
    例：R の直後の R・R'・R2 は、まとめて 1 手で書けるので除く。向かい合う面（R と L）は順番を
        決めて片方だけ残す。cube.move_face(move) が使える。
    除いても最短解を見落とさない理由を説明し、count_states_by_depth や BFS の生成状態数で効果を測る。
    """
    raise NotImplementedError("学生実装課題（Level 3）")


class RingBufferQueue:
    """L3-7：容量を決めたリストと、先頭・末尾の位置（インデックス）を使うキュー（リングバッファー）。
    - enqueue(x)：末尾に追加。満杯なら例外を出す（**黙ってデータを捨てない**。BFS の状態が消えてしまうため）
    - dequeue()：先頭を取り出す。空なら例外
    - __len__()：入っている数
    collections.deque と、list の pop(0) と、このクラスの速さを比べる。
    （collections.deque は、このような固定長のリングバッファーそのものではない。）
    """

    def __init__(self, capacity):
        raise NotImplementedError("学生実装課題（Level 3）")

    def enqueue(self, x):
        raise NotImplementedError("学生実装課題（Level 3）")

    def dequeue(self):
        raise NotImplementedError("学生実装課題（Level 3）")

    def __len__(self):
        raise NotImplementedError("学生実装課題（Level 3）")

