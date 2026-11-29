"""B-1：コマンドラインでの動作確認（Notebook を使わない場合）【教員提供コード】

    python starter.py

1. 状態数（3×3×3 と 4×4×4）を表示する
2. 3×3×3 キューブをスクランブルして表示する
3. search.py の BFS を実行する（未実装なら [スキップ] と表示する）
探索は小さい制限（深さ 4、生成状態数 20 万）で実行するので、すぐに終わります。
"""

import checker
import cube
import search
import state_space
import visualization

s3 = state_space.states_3x3x3()
s4 = state_space.states_4x4x4()
print("=== 状態数（キューブ全体の向きの違いは同一視、4×4×4 は同色センターを区別しない）===")
print(f"3×3×3: {s3:,}  (約 {s3:.2e})")
print(f"4×4×4: {s4:,}  (約 {s4:.2e})")
print()

scramble = "R U F'"            # 3 手のスクランブル（変更して試してみよう）
start = cube.scramble(scramble)
visualization.print_cube(cube.solved_state(), "=== 完成状態 ===")
print()
visualization.print_cube(start, f"=== スクランブル（{scramble}）後の状態 ===")
print()

print("=== BFS（search.bfs）===")
result = checker.run_if_implemented("BFS", lambda: search.bfs(start, max_depth=4, max_nodes=200_000))
if result is not None:
    print(result.summary())
    if result.solution is not None:
        print("解を適用して完成するか:", cube.apply_moves(start, result.solution) == cube.solved_state())
