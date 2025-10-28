import os, sys
ROOT = r"D:\Study\Master\HK1_2025\Giải thuật nâng cao\BTL"
if ROOT not in sys.path: sys.path.insert(0, ROOT)

from aco_coverage.aco.planner import run_planner

mp = os.path.join(ROOT, "aco_coverage", "maps", "room_empty_32x32.txt")
print("[DBG] calling ACO only...")
grid, path, m = run_planner(mp, method="aco")
print("[DBG] ACO result:", m)
