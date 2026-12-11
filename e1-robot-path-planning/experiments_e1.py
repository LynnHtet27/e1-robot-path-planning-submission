import csv
import random
import statistics
import time
from grid_map import count_edges, parse_map, passable_cells
from search import ALGORITHMS


def make_random_map(width, height, obstacle_rate, rng):
    rows = [["."] * width for _ in range(height)]
    for r in range(height):
        for c in range(width):
            if (r, c) not in ((0, 0), (height - 1, width - 1)) and rng.random() < obstacle_rate:
                rows[r][c] = "#"
    rows[0][0] = "S"
    rows[height - 1][width - 1] = "G"
    return parse_map("\n".join("".join(row) for row in rows))


def main():
    sizes = [(15, 15), (25, 25)]
    densities = [0.0, 0.1, 0.2, 0.3]
    seeds = [101, 102, 103, 104, 105]
    repeats = 5

    out_rows = []
    for w, h in sizes:
        for p in densities:
            for seed in seeds:
                rng = random.Random(seed)
                grid_map = make_random_map(w, h, p, rng)
                v = len(passable_cells(grid_map))
                e = count_edges(grid_map)
                for name, fn in ALGORITHMS:
                    times = []
                    last = None
                    for _ in range(repeats):
                        t0 = time.perf_counter()
                        last = fn(grid_map)
                        times.append(time.perf_counter() - t0)
                    out_rows.append({
                        "width": w, "height": h, "density": p, "seed": seed,
                        "V": v, "E": e, "algorithm": name,
                        "found": last["found"], "length": last["length"],
                        "expanded": last["expanded"],
                        "time_median_ms": statistics.median(times) * 1000,
                        "time_mean_ms": statistics.mean(times) * 1000,
                    })

    with open("results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"Saved {len(out_rows)} rows to results.csv")


if __name__ == "__main__":
    main()
