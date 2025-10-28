
import os, csv
from ..src.aco_coverage.aco.planner import run_planner

def main():
    maps_dir = os.path.join(os.path.dirname(__file__), "maps")
    maps = [f for f in os.listdir(maps_dir) if f.endswith(".txt")]
    methods = ["lawnmower", "aco"]
    rows = []
    for m in maps:
        for method in methods:
            grid, path, metrics = run_planner(os.path.join(maps_dir, m), method=method)
            rows.append({
                "map": m,
                "method": method,
                **metrics
            })
            print(m, method, metrics)

    out_csv = os.path.join(os.path.dirname(__file__), "results.csv")
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("Saved:", out_csv)

if __name__ == "__main__":
    main()
