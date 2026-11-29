"""B-1：探索の共通基盤（【教員提供コード】このファイルは編集しなくてよい）

探索アルゴリズム（BFS・DFS など）の結果を同じ形で記録し、探索の制限（ノード数・時間）を管理する。
探索アルゴリズムそのもの（キュー・スタック・訪問済みの管理）は、学生が search.py に実装する。

■ 探索の結果（status）
    SOLVED       "solved"      : 解を発見した
    NOT_FOUND    "not_found"   : 制限に一度もかからずに、到達できる状態をすべて調べたが、解がなかった
    DEPTH_LIMIT  "depth_limit" : 深さ制限 max_depth までに解がなかった（もっと深くに解があるかもしれない）
    NODE_LIMIT   "node_limit"  : 生成した状態の数が max_nodes に達したので打ち切った
    TIME_LIMIT   "time_limit"  : 探索時間が timeout_seconds に達したので打ち切った
  制限による打ち切り（DEPTH_LIMIT・NODE_LIMIT・TIME_LIMIT）は「解が存在しない」ことの証明ではない。

■ 数え方（すべての探索アルゴリズムで同じにする）
    展開（expand）  : 状態を 1 つ取り出して、次の状態を作り始めること   → monitor.on_expand(depth)
    生成（generate）: 次の状態を 1 つ作ること                            → monitor.on_generate()
    重複（duplicate）: 生成した状態が、すでに記録済みだったこと           → monitor.on_duplicate()
    探索候補の数     : キュー・スタックに入っている状態の数              → monitor.on_frontier(len(queue))
    訪問済み状態数   : 記録した状態の数（visited・parent の大きさ）       → monitor.finish(..., visited=...)
"""

import time
from dataclasses import dataclass, field

SOLVED = "solved"
NOT_FOUND = "not_found"
DEPTH_LIMIT = "depth_limit"
NODE_LIMIT = "node_limit"
TIME_LIMIT = "time_limit"
STATUSES = (SOLVED, NOT_FOUND, DEPTH_LIMIT, NODE_LIMIT, TIME_LIMIT)

STATUS_TEXT = {
    SOLVED: "解を発見",
    NOT_FOUND: "到達できる範囲に解がない",
    DEPTH_LIMIT: "深さ制限に到達（この深さまでに解がない）",
    NODE_LIMIT: "ノード数制限に到達（打ち切り）",
    TIME_LIMIT: "時間制限に到達（打ち切り）",
}

# 学生の PC で安全に動く既定値（3×3×3 で深さ 4 まで調べると、生成状態数は約 6 万）
DEFAULT_MAX_DEPTH = 4
DEFAULT_MAX_NODES = 200_000
DEFAULT_TIMEOUT = 10.0
HARD_MAX_NODES = 3_000_000                # これより大きい max_nodes は受け付けない（メモリ不足を防ぐ）
_KEEP_DEPTHS = 1000                       # 展開した深さの記録は、最初の 1000 回分だけ残す


@dataclass
class SearchResult:
    """探索の結果"""
    algorithm: str
    status: str
    solution: list = None                 # 解の操作列（SOLVED のときだけ。それ以外は None）
    expanded: int = 0                     # 展開ノード数
    generated: int = 0                    # 生成状態数
    duplicates: int = 0                   # 重複状態数（生成したが記録済みだった数）
    max_frontier: int = 0                 # 探索候補（キュー・スタック）の最大の大きさ
    visited: int = 0                      # 訪問済み状態数（記録した状態の数）
    elapsed: float = 0.0                  # 探索時間（秒）
    expanded_depths: list = field(default_factory=list, repr=False)   # 展開した順の深さ（最初の 1000 回）

    @property
    def found(self):
        return self.status == SOLVED

    @property
    def solution_length(self):
        return None if self.solution is None else len(self.solution)

    def summary(self):
        """結果を 1 行の文字列にする"""
        sol = "-" if self.solution is None else (" ".join(self.solution) or "（0 手）")
        return (f"{self.algorithm}: {STATUS_TEXT.get(self.status, self.status)} / 解: {sol} / "
                f"展開 {self.expanded:,} / 生成 {self.generated:,} / 重複 {self.duplicates:,} / "
                f"最大候補数 {self.max_frontier:,} / 訪問済み {self.visited:,} / {self.elapsed:.4f} 秒")


def check_limits(max_depth, max_nodes, timeout_seconds):
    """探索の制限が正しい値かを確かめる（正しくなければ ValueError）"""
    if not isinstance(max_depth, int) or max_depth < 0:
        raise ValueError(f"max_depth は 0 以上の整数にしてください: {max_depth!r}")
    if not isinstance(max_nodes, int) or not 1 <= max_nodes <= HARD_MAX_NODES:
        raise ValueError(f"max_nodes は 1 以上 {HARD_MAX_NODES:,} 以下の整数にしてください: {max_nodes!r}")
    if not isinstance(timeout_seconds, (int, float)) or timeout_seconds <= 0:
        raise ValueError(f"timeout_seconds は正の数にしてください: {timeout_seconds!r}")


class SearchMonitor:
    """探索の数を数え、制限に達したかを判定する

    使い方（探索関数の中で）:
        monitor = SearchMonitor("BFS", max_nodes, timeout_seconds)
        ...
        reason = monitor.stop_reason()   # ループの先頭で毎回確かめる
        if reason is not None:
            return monitor.finish(reason, visited=len(parent))
    """

    def __init__(self, algorithm, max_nodes=DEFAULT_MAX_NODES, timeout_seconds=DEFAULT_TIMEOUT):
        self.algorithm = algorithm
        self.max_nodes = max_nodes
        self.timeout_seconds = timeout_seconds
        self.expanded = 0
        self.generated = 0
        self.duplicates = 0
        self.max_frontier = 0
        self.expanded_depths = []
        self._start = time.perf_counter()

    def on_expand(self, depth):
        """状態を 1 つ展開する（depth：その状態の深さ＝開始状態からの手数）"""
        self.expanded += 1
        if len(self.expanded_depths) < _KEEP_DEPTHS:
            self.expanded_depths.append(depth)

    def on_generate(self):
        """次の状態を 1 つ生成した"""
        self.generated += 1

    def on_duplicate(self):
        """生成した状態が、すでに記録済みだった"""
        self.duplicates += 1

    def on_frontier(self, size):
        """探索候補（キュー・スタック）の今の大きさを知らせる（最大値を記録する）"""
        if size > self.max_frontier:
            self.max_frontier = size

    def elapsed(self):
        return time.perf_counter() - self._start

    def stop_reason(self):
        """制限に達していれば NODE_LIMIT か TIME_LIMIT を、まだなら None を返す"""
        if self.generated >= self.max_nodes:
            return NODE_LIMIT
        if self.elapsed() >= self.timeout_seconds:
            return TIME_LIMIT
        return None

    def finish(self, status, solution=None, visited=0):
        """探索を終えて SearchResult を返す"""
        if status not in STATUSES:
            raise ValueError(f"status は {STATUSES} のどれかです: {status!r}")
        if status == SOLVED and solution is None:
            raise ValueError("SOLVED のときは solution（操作のリスト）を渡してください")
        if status != SOLVED:
            solution = None
        return SearchResult(self.algorithm, status, None if solution is None else list(solution),
                            self.expanded, self.generated, self.duplicates, self.max_frontier,
                            visited, self.elapsed(), list(self.expanded_depths))
