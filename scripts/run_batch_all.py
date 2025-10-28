import os, sys, glob, csv

ROOT = r"D:\Study\Master\HK1_2025\Giải thuật nâng cao\BTL"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from ..src.aco_coverage.aco.planner import run_planner

MAP_DIR = os.path.join(ROOT, r"aco_coverage\maps")
OUT_CSV = os.path.join(ROOT, r"aco_coverage\results.csv")

def main():
    maps = sorted(glob.glob(os.path.join(MAP_DIR, "*.txt")))
    if not maps:
        print("No maps found at:", MAP_DIR)
        return

    rows = []
    for mp in maps:
        for method in ("lawnmower", "aco"):
            grid, path, m = run_planner(mp, method=method)
            rows.append({"map": os.path.basename(mp), "method": method, **m})

    # ghi nối tiếp, thêm header nếu file chưa tồn tại
    write_header = not os.path.exists(OUT_CSV)
    with open(OUT_CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["map","method","coverage","len","turns","overlap","time_sec"])
        if write_header:
            w.writeheader()
        w.writerows(rows)

    print("Appended", len(rows), "rows to:", OUT_CSV)

if __name__ == "__main__":
    main()