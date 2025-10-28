# src/aco_coverage/viz.py
import os
import numpy as np
import matplotlib.pyplot as plt

def _to_array(grid):
    # grid.grid có thể là list hoặc numpy; ép về numpy
    arr = grid.grid
    if not isinstance(arr, np.ndarray):
        arr = np.array(arr)
    return arr

def draw_path(grid, path, out_png):
    os.makedirs(os.path.dirname(out_png) or ".", exist_ok=True)
    arr = _to_array(grid)

    # 1 = obstacle, 0 = free (chuẩn hoá: coi !=0 là tường)
    img = (arr != 0).astype(float)

    plt.figure(figsize=(6, 6))
    plt.imshow(img, origin="lower")

    if path:
        xs = [p[0] for p in path]
        ys = [p[1] for p in path]
        plt.plot(xs, ys, linewidth=1)
        plt.scatter([xs[0]], [ys[0]], s=18)   # start
        plt.scatter([xs[-1]], [ys[-1]], s=18) # end

    plt.title(os.path.basename(out_png))
    plt.tight_layout()
    plt.savefig(out_png, dpi=220)
    plt.close()
    print("Saved:", out_png)
