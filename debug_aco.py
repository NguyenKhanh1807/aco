import os, sys, traceback
import time

ROOT = r"D:\Study\Master\HK1_2025\Giải thuật nâng cao\BTL"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

print("[DBG] sys.version =", sys.version)
print("[DBG] sys.path[0] =", sys.path[0])

try:
    from aco_coverage.aco.planner import run_planner
    print("[DBG] imported run_planner OK")
except Exception as e:
    print("[IMP ERR]", type(e).__name__, e)
    traceback.print_exc()
    raise

# Thử map nhỏ trước để log nhanh:
mp = os.path.join(ROOT, "aco_coverage", "maps", "room_empty_32x32.txt")
print("[DBG] map =", mp, "exists? ", os.path.exists(mp))
t0 = time.time()
grid, path, m = run_planner(mp, method="aco")
print("[ACO OK]", m, "time=", time.time()-t0, "s")

# Chạy baseline để so sánh
try:
    grid, path, m = run_planner(mp, method="lawnmower")
    print("[BASELINE OK]", m)
except Exception as e:
    print("[BASELINE ERR]", type(e).__name__, e)
    traceback.print_exc()

# Chạy ACO riêng, bắt hết lỗi
try:
    t0 = time.time()
    grid, path, m = run_planner(mp, method="aco")
    print("[ACO OK]", m, "time=", time.time()-t0, "s")
except Exception as e:
    print("[ACO ERR]", type(e).__name__, e)
    traceback.print_exc()
