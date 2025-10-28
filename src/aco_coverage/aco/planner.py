import time
from .grid import Grid
from .aco import ACOCoverage
from ..baselines.lawnmower import lawnmower_path

def run_planner(map_path, method="aco"):
    print(f"[RUN] planner map={map_path} method={method}")  # <--- LOG
    grid = Grid.from_txt(map_path)
    t0 = time.time()
    if method == "aco":
        # TẠM GIẢM TẢI để debug nhanh
        aco = ACOCoverage(grid, ants=4, iters=6)
        path, metrics = aco.run(start=(0,0))
    elif method == "lawnmower":
        path, metrics = lawnmower_path(grid)
    else:
        raise ValueError("Unknown method: " + method)
    metrics["time_sec"] = time.time() - t0
    print(f"[RUN] done method={method} metrics={metrics}")  # <--- LOG
    return grid, path, metrics
