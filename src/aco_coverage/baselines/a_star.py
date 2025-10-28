
import heapq

def a_star(grid, start, goal):
    def h(p):
        return abs(p[0]-goal[0]) + abs(p[1]-goal[1])
    openh = [(h(start), 0, start, None)]
    came = {}
    g = {start: 0}
    seen = set()
    while openh:
        f, gc, p, parent = heapq.heappop(openh)
        if p in seen: 
            continue
        seen.add(p)
        came[p] = parent
        if p == goal:
            break
        for nb in grid.neighbors(p):
            ng = gc + 1
            if ng < g.get(nb, 1e18):
                g[nb] = ng
                heapq.heappush(openh, (ng + h(nb), ng, nb, p))

    if goal not in came:
        return []

    # reconstruct
    path = []
    cur = goal
    while cur is not None:
        path.append(cur)
        cur = came.get(cur)
    path.reverse()
    return path
