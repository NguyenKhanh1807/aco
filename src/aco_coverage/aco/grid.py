
import math
from collections import deque

class Grid:
    def __init__(self, grid, allow_diagonal=False):
        self.grid = grid  # 2D list of 0/1 (0 free, 1 obstacle)
        self.h = len(grid)
        self.w = len(grid[0]) if self.h > 0 else 0
        self.allow_diagonal = allow_diagonal
        self.visited = [[False]*self.w for _ in range(self.h)]

    @staticmethod
    def from_txt(path):
        with open(path, "r") as f:
            rows = [line.strip() for line in f if line.strip()]
        grid = [[1 if ch == '1' else 0 for ch in row] for row in rows]
        return Grid(grid)

    def in_bounds(self, p):
        y, x = p
        return 0 <= y < self.h and 0 <= x < self.w

    def free(self, p):
        y, x = p
        return self.grid[y][x] == 0

    def neighbors(self, p):
        y, x = p
        dirs4 = [(-1,0),(1,0),(0,-1),(0,1)]
        dirs8 = dirs4 + [(-1,-1),(-1,1),(1,-1),(1,1)]
        dirs = dirs8 if self.allow_diagonal else dirs4
        for dy, dx in dirs:
            q = (y+dy, x+dx)
            if self.in_bounds(q) and self.free(q):
                yield q

    def mark(self, p):
        y, x = p
        self.visited[y][x] = True

    def is_visited(self, p):
        y, x = p
        return self.visited[y][x]

    def percent_coverage(self):
        total = sum(1 for y in range(self.h) for x in range(self.w) if self.grid[y][x] == 0)
        v = sum(1 for y in range(self.h) for x in range(self.w) if self.grid[y][x] == 0 and self.visited[y][x])
        return 100.0 * v / max(1, total)

    def dist_to_nearest_unvisited(self, start):
        # BFS distance on free cells to nearest unvisited
        if not self.in_bounds(start) or not self.free(start):
            return float('inf')
        if not self.is_visited(start):
            return 0
        q = deque([(start, 0)])
        seen = {start}
        while q:
            p, d = q.popleft()
            for nb in self.neighbors(p):
                if nb in seen: 
                    continue
                if not self.is_visited(nb):
                    return d + 1
                seen.add(nb)
                q.append((nb, d+1))
        return float('inf')

    def direction(self, a, b):
        ay, ax = a; by, bx = b
        return (by - ay, bx - ax)

    @staticmethod
    def opposite(dir_vec):
        if dir_vec is None: return None
        dy, dx = dir_vec
        return (-dy, -dx)

def path_length(path):
    if not path: return 0
    length = 0.0
    for i in range(1, len(path)):
        y0,x0 = path[i-1]
        y1,x1 = path[i]
        # cost 1 for 4-neigh; sqrt(2) if diagonal
        dy, dx = abs(y1-y0), abs(x1-x0)
        step = math.sqrt(2) if (dy==1 and dx==1) else 1.0
        length += step
    return length

def count_turns(path):
    if len(path) < 3: return 0
    turns = 0
    def d(a,b): return (b[0]-a[0], b[1]-a[1])
    for i in range(2, len(path)):
        if d(path[i-2], path[i-1]) != d(path[i-1], path[i]):
            turns += 1
    return turns
