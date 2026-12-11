import csv
import math
import random
import statistics
import time
from experiments_e1 import make_random_map
from search import a_star, manhattan_distance


def zero_heuristic(cell, goal):
    return 0


def euclidean_distance(cell, goal):
    return math.hypot(cell[0] - goal[0], cell[1] - goal[1])


def main():
    heuristics = [
        ("h=0", zero_heuristic),
        ("manhattan", manhattan_distance),
        ("euclidean", euclidean_distance),
    ]
    rows_out = []
    for w, h in [(15, 15), (25, 25)]:
        for p in [0.1, 0.2, 0.3]:
            for seed in [101, 102, 103, 104, 105]:
                m = make_random_map(w, h, p, random.Random(seed))
                for label, h_fn in heuristics:
                    times = []
                    res = None
                    for _ in range(5):
                        t0 = time.perf_counter()
                        res = a_star(m, heuristic=h_fn)
                        times.append(time.perf_counter() - t0)
                    rows_out.append({
                        "size": f"{w}x{h}", "density": p, "seed": seed,
                        "heuristic": label, "found": res["found"],
                        "length": res["length"], "expanded": res["expanded"],
                        "time_median_ms": statistics.median(times) * 1000,
                    })
    with open("adv_b_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        writer.writeheader()
        writer.writerows(rows_out)
    print(f"Saved {len(rows_out)} rows to adv_b_results.csv")


if __name__ == "__main__":
    main()
