# viz_path.py
import os, sys, time
import numpy as np
import matplotlib.pyplot as plt

ROOT = r"D:\Study\Master\HK1_2025\Giải thuật nâng cao\BTL"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from aco_coverage.aco.planner import run_planner
from aco_coverage.aco.grid import Grid

OUT_DIR = os.path.join(ROOT, r"aco_coverage")
os.makedirs(OUT_DIR, exist_ok=True)

def draw_path(grid: Grid, path, out_png):
    # grid.grid là list-of-lists -> ép về numpy array trước khi so sánh
    arr = np.array(grid.grid, dtype=np.int32)  # 0=free, 1=obstacle
    img = (arr != 0).astype(float)             # 1.0 = obstacle (tô đậm), 0.0 = free

    plt.figure(figsize=(6, 6))
    # origin='lower' để toạ độ (x,y) hiển thị đúng như trong path
    plt.imshow(img, origin="lower", cmap="Greys", interpolation="nearest")

    if path:
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]
        # vẽ đường đi
        plt.plot(xs, ys, linewidth=1.2)
        # đánh dấu điểm đầu/cuối
        plt.scatter([xs[0]],[ys[0]], s=30)   # start
        plt.scatter([xs[-1]],[ys[-1]], s=30) # end

    plt.title(os.path.basename(out_png))
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_png, dpi=220)
    plt.close()
    print("Saved:", out_png)

def run_and_viz(map_path, method, out_png):
    print(f"[RUN] planner map={map_path} method={method}")
    grid, path, m = run_planner(map_path, method=method)
    draw_path(grid, path, out_png)
    print("[RUN] done method=", method, "metrics=", m)

if __name__ == "__main__":
    mp = os.path.join(ROOT, r"aco_coverage\maps\warehouse_64x64.txt")
    run_and_viz(mp, "lawnmower", os.path.join(OUT_DIR, "viz_warehouse_lawnmower.png"))
    run_and_viz(mp, "aco",       os.path.join(OUT_DIR, "viz_warehouse_aco.png"))