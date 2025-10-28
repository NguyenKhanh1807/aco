import random
import time
from collections import defaultdict
from .grid import Grid, path_length, count_turns
from ..baselines.a_star import a_star  # dùng khi cần backtrack


class ACOCoverage:
    def __init__(
        self,
        grid: Grid,
        alpha: float = 1.0,
        beta: float = 4.0,
        rho: float = 0.2,
        ants: int = 8,
        iters: int = 20,
        revisit_penalty: float = 0.8,
        turn_penalty: float = 0.1,
        allow_diagonal: bool = False,
        verbose: bool = True,
    ):
        self.grid = grid
        self.alpha = alpha
        self.beta = beta
        self.rho = rho
        self.ants = ants
        self.iters = iters
        self.revisit_penalty = revisit_penalty
        self.turn_penalty = turn_penalty
        self.allow_diagonal = allow_diagonal
        self.tau = defaultdict(lambda: 0.1)  # pheromone mặc định
        self.VERBOSE = verbose

    # ----------------- helpers -----------------
    def _neighbors(self, p):
        return list(self.grid.neighbors(p))

    def _nearest_unvisited_cell(self, start):
        """BFS tìm ô trống chưa thăm gần nhất."""
        from collections import deque
        if not self.grid.in_bounds(start) or not self.grid.free(start):
            return None
        if not self.grid.is_visited(start):
            return start
        q = deque([start])
        seen = {start}
        while q:
            p = q.popleft()
            for nb in self.grid.neighbors(p):
                if nb in seen:
                    continue
                if not self.grid.is_visited(nb):
                    return nb
                seen.add(nb)
                q.append(nb)
        return None

    # ----------------- ACO core -----------------
    def _select_move(self, pos, prev_dir):
        moves = self._neighbors(pos)
        if not moves:
            return None

        # Ưu tiên ô-chưa-đến: nếu có thì chỉ xét nhóm này
        unvisited = [n for n in moves if not self.grid.is_visited(n)]
        cand = unvisited if unvisited else moves

        weights = []
        for nxt in cand:
            edge = (pos, nxt)
            tau_e = self.tau[edge]

            # Heuristic nhẹ: ưu tiên ô chưa đến
            h_visit = 2.0 if not self.grid.is_visited(nxt) else 0.5
            # h_dist = 1.0 / (1 + self.grid.dist_to_nearest_unvisited(nxt))  # (đang tắt để tránh BFS nặng)
            h_dist = 1.0

            eta = h_visit * h_dist
            w = (tau_e ** self.alpha) * (eta ** self.beta)

            # Phạt quay đầu & đi lại ô cũ
            if prev_dir and self.grid.direction(pos, nxt) == self.grid.opposite(prev_dir):
                w *= (1.0 - self.turn_penalty)
            if self.grid.is_visited(nxt):
                w *= (1.0 - self.revisit_penalty)

            weights.append((nxt, max(w, 1e-12)))

        # Roulette-wheel selection
        total = sum(w for _, w in weights)
        r = random.random() * total if total > 0 else 0.0
        acc = 0.0
        for nxt, w in weights:
            acc += w
            if acc >= r:
                return nxt
        return cand[0] if cand else None

    def _global_update(self, solutions):
        # bay hơi
        for e in list(self.tau.keys()):
            self.tau[e] *= (1 - self.rho)
        # lắng đọng: thưởng đường ngắn & ít overlap
        for path, metrics in solutions:
            q = 1.0 / (metrics["len"] * (1.0 + metrics.get("overlap", 0.0)))
            for i in range(1, len(path)):
                e = (path[i - 1], path[i])
                self.tau[e] += self.rho * q

    # ----------------- main run -----------------
    def run(self, start=(0, 0), deadline_sec: float | None = None):
        if self.VERBOSE:
            print(f"[ACO] start ants={self.ants} iters={self.iters}")

        best = None
        best_metrics = None
        it_best_path, it_best = None, None  # fallback

        for it in range(self.iters):
            # dừng theo deadline (nếu có)
            if deadline_sec is not None and time.time() >= deadline_sec:
                break

            if self.VERBOSE:
                print(f"[ACO] iter {it + 1}/{self.iters}")

            solutions = []

            for _ in range(self.ants):
                if deadline_sec is not None and time.time() >= deadline_sec:
                    break

                # backup visited cho mỗi ant
                visited_backup = [row[:] for row in self.grid.visited]
                path = []
                pos = start if self.grid.free(start) else (0, 0)
                prev_dir = None
                steps = 0
                stagnant = 0  # đếm số bước KHÔNG mở rộng ô mới

                # mark start
                if self.grid.free(pos):
                    self.grid.mark(pos)
                    path.append(pos)

                # giới hạn bước theo số ô trống
                free_cells = sum(
                    1
                    for y in range(self.grid.h)
                    for x in range(self.grid.w)
                    if self.grid.grid[y][x] == 0
                )
                max_steps = max(120, int(1.5 * free_cells))  # đủ thoáng để mở rộng

                while steps < max_steps and self.grid.percent_coverage() < 99.5:
                    if deadline_sec is not None and time.time() >= deadline_sec:
                        break

                    nxt = self._select_move(pos, prev_dir)
                    if nxt is None:
                        # không có nước đi — cố gắng backtrack nhẹ
                        target = self._nearest_unvisited_cell(pos)
                        if not target:
                            break
                        bt_path = a_star(self.grid, pos, target) or []
                        if 1 < len(bt_path) <= 200:
                            # đi theo đường backtrack (không local-update để rẻ)
                            for step in bt_path[1:]:
                                if deadline_sec is not None and time.time() >= deadline_sec:
                                    break
                                prev_dir = self.grid.direction(pos, step)
                                pos = step
                                path.append(pos)
                                if not self.grid.is_visited(pos):
                                    self.grid.mark(pos)
                                    stagnant = 0
                                else:
                                    stagnant += 1
                                steps += 1
                                if self.VERBOSE and steps % 80 == 0:
                                    print(f"[ACO]  steps={steps} cov={self.grid.percent_coverage():.2f}% (bt)")
                                if steps >= max_steps or self.grid.percent_coverage() >= 99.5:
                                    break
                            continue
                        else:
                            break

                    # local pheromone update (nhẹ)
                    e_local = (pos, nxt)
                    self.tau[e_local] = (1 - 0.1) * self.tau[e_local] + 0.1 * 0.1

                    # di chuyển
                    prev_dir = self.grid.direction(pos, nxt)
                    pos = nxt
                    path.append(pos)

                    # đếm stagnant trước khi mark
                    if not self.grid.is_visited(pos):
                        self.grid.mark(pos)
                        stagnant = 0
                    else:
                        stagnant += 1

                    steps += 1
                    if self.VERBOSE and steps % 80 == 0:
                        print(f"[ACO]  steps={steps} cov={self.grid.percent_coverage():.2f}%")

                    # nếu đi quá nhiều bước mà không mở rộng ô mới → backtrack
                    if stagnant >= 25:
                        target = self._nearest_unvisited_cell(pos)
                        if target:
                            bt_path = a_star(self.grid, pos, target) or []
                            if 1 < len(bt_path) <= 200:
                                for step in bt_path[1:]:
                                    if deadline_sec is not None and time.time() >= deadline_sec:
                                        break
                                    prev_dir = self.grid.direction(pos, step)
                                    pos = step
                                    path.append(pos)
                                    if not self.grid.is_visited(pos):
                                        self.grid.mark(pos)
                                        stagnant = 0
                                    else:
                                        stagnant += 1
                                    steps += 1
                                    if self.VERBOSE and steps % 80 == 0:
                                        print(f"[ACO]  steps={steps} cov={self.grid.percent_coverage():.2f}% (bt2)")
                                    if steps >= max_steps or self.grid.percent_coverage() >= 99.5:
                                        break
                        stagnant = 0  # reset dù backtrack thành công hay không

                # metrics cho ant
                plen = path_length(path)
                turns = count_turns(path)
                seen = set()
                overlap = 0
                for p in path:
                    if p in seen:
                        overlap += 1
                    seen.add(p)
                overlap_ratio = overlap / max(1, len(path))
                metrics = {
                    "coverage": self.grid.percent_coverage(),
                    "len": plen,
                    "turns": turns,
                    "overlap": overlap_ratio,
                }
                solutions.append((path, metrics))
                # khôi phục cho ant kế tiếp
                self.grid.visited = [row[:] for row in visited_backup]

            if not solutions:
                if self.VERBOSE:
                    print("[ACO]  WARNING: no solutions in this iteration")
                continue

            # best của iteration
            solutions.sort(key=lambda pm: (-pm[1]["coverage"], pm[1]["len"]))
            it_best_path, it_best = solutions[0]
            if self.VERBOSE:
                print(f"[ACO]  iter_best coverage={it_best['coverage']:.2f}% len={it_best['len']:.0f}")

            # best toàn cục
            if (
                best_metrics is None
                or it_best["coverage"] > best_metrics["coverage"]
                or (it_best["coverage"] == best_metrics["coverage"] and it_best["len"] < best_metrics["len"])
            ):
                best, best_metrics = it_best_path, it_best

            # cập nhật pheromone
            self._global_update(solutions)

            # early stop
            if best_metrics and best_metrics["coverage"] >= 99.5:
                break

        # fallback an toàn
        if best is None:
            best, best_metrics = it_best_path, it_best

        # đánh dấu lại visited theo best path
        for y in range(self.grid.h):
            for x in range(self.grid.w):
                self.grid.visited[y][x] = False
        if best:
            for p in best:
                self.grid.mark(p)

        if self.VERBOSE and best_metrics:
            print(f"[ACO] done best_coverage={best_metrics['coverage']:.2f}% len={best_metrics['len']:.0f}")
        return best, best_metrics
