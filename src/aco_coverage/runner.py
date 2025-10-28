# src/aco_coverage/runner.py
import os, csv, glob, time
from .baselines.lawnmower import lawnmower_path
from .aco.aco import ACOCoverage
from .utils.io import load_grid  # <--- dùng loader mới

def run_planner(map_path: str, method: str):
    grid = load_grid(map_path)  # <--- thay vì Grid.from_file
    t0 = time.time()

    if method == "aco":
        aco = ACOCoverage(grid, ants=10, iters=35, verbose=False)
        # chống runaway: deadline 20s
        deadline = time.time() + 20.0
        path, metrics = aco.run(start=(0, 0), deadline_sec=deadline)
    elif method == "lawnmower":
        path, metrics = lawnmower_path(grid)
    else:
        raise ValueError(f"unknown method: {method}")

    metrics["time_sec"] = time.time() - t0
    return grid, path, metrics


def run_batch(maps_dir: str, out_csv: str, only_maps=None):
    maps = sorted(glob.glob(os.path.join(maps_dir, "*.txt")))
    if only_maps:
        maps = list(only_maps)

    os.makedirs(os.path.dirname(out_csv) or ".", exist_ok=True)
    write_header = not os.path.exists(out_csv)

    with open(out_csv, "a", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(
            f,
            fieldnames=["map", "method", "coverage", "len", "turns", "overlap", "time_sec"],
        )
        if write_header:
            wr.writeheader()

        for mp in maps:
            for method in ("lawnmower", "aco"):
                _, _, m = run_planner(mp, method)
                wr.writerow({"map": os.path.basename(mp), "method": method, **m})
                print(os.path.basename(mp), method, m)
