"""【教員用】テスト用スクランブル data/scramble_cases.json を作る

- スクランブルの操作列は、このスクリプトの中に固定して書く（ランダムなものは seed を固定して作る）。
- 最短手数（optimal_htm）は、教員用参照実装（solutions/search.py、Git 管理外）の BFS で確かめた値だけを書く。
  BFS では重すぎるもの（6 手）は双方向 BFS で求め、verified_by に書く。参照実装がない環境では作らない。
- このスクリプトは学生に配布しない。

使い方（b1-rubiks-cube-solving ディレクトリで）:
    <python> scripts/build_scramble_cases.py
"""

import importlib.util
import json
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_DIR))

import cube  # noqa: E402

OUTPUT = PROJECT_DIR / "data" / "scramble_cases.json"
SEED = 2026

# (id, size, scramble, 目的, 最短手数の求め方: "bfs" / "bibfs" / None（求めない）)
CASES = [
    ("solved", 3, "", "完成状態（0 手）", "bfs"),
    ("one_R", 3, "R", "1 回の回転", "bfs"),
    ("one_U2", 3, "U2", "1 回の回転（180 度）", "bfs"),
    ("one_Fp", 3, "F'", "1 回の回転（逆回転）", "bfs"),
    ("two_R_U", 3, "R U", "2 回の回転", "bfs"),
    ("two_same_face", 3, "R R", "同じ面を 2 回（R2 の 1 手と同じ状態。スクランブルの手数 ≠ 最短手数）", "bfs"),
    ("inverse_cancel", 3, "R U U'", "逆操作を含む（U U' が打ち消し合う）", "bfs"),
    ("opposite_faces", 3, "R L R'", "向かい合う面（R と L は順番を入れ替えても同じ。最短は 1 手）", "bfs"),
    ("three_R_U_Fp", 3, "R U F'", "3 回の回転", "bfs"),
    ("three_F_R2_Up", 3, "F R2 U'", "異なる面の 3 回の回転", "bfs"),
    ("three_opposite_pair", 3, "U' F' B", "向かい合う面（F と B）を含む 3 手。単純な visited の DFS が深さ 3 の解を見落とす例", "bfs"),
    ("four_sexy", 3, "R U R' U'", "4 回の回転（よく使われる手順）", "bfs"),
    ("four_mixed", 3, "R U F' D2", "4 回の回転", "bfs"),
    ("five_mixed", 3, "R U F' D2 L", "5 回の回転（既定のノード数制限では BFS が打ち切られる）", "bibfs"),
    ("six_mixed", 3, "R U F' D2 L B'", "6 回の回転（深さ制限・ノード数制限の実験用）", "bibfs"),
    ("random8_seed2026", 3, None, "seed 2026 のランダムな 8 手（ノード数制限に達する実験用。最短は 8 手より短い）", "bibfs"),
    ("2x2_three", 2, "R U F'", "2×2×2 の 3 回の回転", "bfs"),
    ("2x2_four_sexy", 2, "R U R' U'", "2×2×2 の 4 回の回転", "bfs"),
    ("2x2_bibfs_layer", 2, "F' R2 F2", "2×2×2 の 3 手。双方向 BFS を 1 状態ずつ交互に広げると、4 手の解を返してしまう例", "bfs"),
    ("2x2_random6_seed2026", 2, None, "2×2×2、seed 2026 のランダムな 6 手", "bfs"),
]

SAME_STATE_PAIRS = [
    ["R R", "R2", "同じ面の 90 度 2 回と 180 度"],
    ["R L", "L R", "向かい合う面は順番を入れ替えても同じ"],
    ["U D'", "D' U", "向かい合う面は順番を入れ替えても同じ"],
    ["R U U'", "R", "逆操作は打ち消し合う"],
    [" ".join(["R U R' U'"] * 6), "", "R U R' U' を 6 回くり返すと完成状態に戻る"],
]


def load_reference():
    path = PROJECT_DIR / "solutions" / "search.py"
    if not path.exists():
        raise SystemExit("solutions/search.py（教員用参照実装）がないため、最短手数を確かめられません")
    spec = importlib.util.spec_from_file_location("reference_search", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    ref = load_reference()
    cases = []
    for case_id, size, scramble, purpose, method in CASES:
        if scramble is None:
            length = int(case_id.split("random")[1].split("_")[0])
            scramble = " ".join(cube.random_scramble(length, seed=SEED, n=size))
        start = cube.scramble(scramble, size)
        optimal, verified_by = None, None
        if method is not None:
            func = ref.bfs if method == "bfs" else ref.bidirectional_bfs
            result = func(start, max_depth=8, max_nodes=3_000_000, timeout_seconds=600)
            if result.status != "solved" or not ref.is_solved(cube.apply_moves(start, result.solution)):
                raise SystemExit(f"{case_id}: 参照実装で解けませんでした（{result.status}）")
            optimal = len(result.solution)
            verified_by = "参照実装の BFS" if method == "bfs" else "参照実装の双方向 BFS"
        cases.append({"id": case_id, "size": size, "scramble": scramble,
                      "scramble_length": len(cube.parse_moves(scramble)),
                      "optimal_htm": optimal, "verified_by": verified_by, "purpose": purpose})
        print(f"{case_id:<22} size={size} 「{scramble}」 最短 {optimal}")
    for a, b, _ in SAME_STATE_PAIRS:
        assert cube.scramble(a) == cube.scramble(b), (a, b)
    data = {
        "description": "B-1 テスト用スクランブル。探索関数にはスクランブル後の状態を渡す（操作列を逆にした解は探索の結果ではない）。",
        "metric": "HTM（90 度・180 度の回転をどちらも 1 手と数える）。操作の集合は cube.default_moves(size)。",
        "optimal_note": "optimal_htm は教員用参照実装で確かめた最短手数。null は求めていない。",
        "random_seed": SEED,
        "cases": cases,
        "same_state_pairs": [{"a": a, "b": b, "note": note} for a, b, note in SAME_STATE_PAIRS],
    }
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"作成: {OUTPUT}")


if __name__ == "__main__":
    main()
