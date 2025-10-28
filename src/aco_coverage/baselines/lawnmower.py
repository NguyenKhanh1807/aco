
from .a_star import a_star
from ..aco.grid import path_length, count_turns

def lawnmower_path(grid):
    path = []
    direction = 1  # 1 => left->right, -1 => right->left
    for y in range(grid.h):
        xs = range(0, grid.w) if direction == 1 else range(grid.w-1, -1, -1)
        for x in xs:
            if grid.free((y,x)):
                path.append((y,x))
        direction *= -1

    # mark visited
    for p in path:
        grid.mark(p)

    metrics = {
        "coverage": grid.percent_coverage(),
        "len": path_length(path),
        "turns": count_turns(path),
        "overlap": 0.0  # naive: no explicit revisit calc in this simple sweep
    }
    return path, metrics
