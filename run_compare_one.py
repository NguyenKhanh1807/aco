import os, sys, time, csv
ROOT = r"D:\Study\Master\HK1_2025\Giải thuật nâng cao\BTL"
if ROOT not in sys.path: sys.path.insert(0, ROOT)

from aco_coverage.aco.planner import run_planner

maps = [r"aco_coverage\maps\warehouse_64x64.txt"]
out_csv = os.path.join(ROOT, "aco_coverage", "results.csv")

rows = []
for m in maps:
    for method in ["lawnmower", "aco"]:
        _, _, metrics = run_planner(os.path.join(ROOT, m), method=method)
        rows.append({"map": os.path.basename(m), "method": method, **metrics})

# append (giữ lại dữ liệu cũ)
fieldnames = ["map","method","coverage","len","turns","overlap","time_sec"]
write_header = not os.path.exists(out_csv)
with open(out_csv, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fieldnames)
    if write_header: w.writeheader()
    for r in rows: w.writerow(r)

print("Appended compare rows to:", out_csv)
