"""
solvers.py — Weighted Maze Solvers

All three solvers are cost-aware:
    BFS  — unweighted by nature; finds fewest-STEPS path (ignores cost)
    DFS  — unweighted; explores deep first (ignores cost)
    A*   — uses actual terrain cost as g(n); finds lowest-COST path

This makes the comparison genuinely interesting:
  BFS/DFS might find a "shorter" path that crosses lots of water,
  while A* finds a longer path that stays on grass and wins on total cost.

Each solver returns:
    {
        "path":       [ [r,c], ... ] from start to end
        "visited":    [ [r,c], ... ] all explored cells in order
        "steps":      number of cells in path
        "total_cost": sum of terrain costs along path
        "explored":   number of cells visited
    }
"""

import heapq
from collections import deque


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _neighbors(maze, row, col):
    """Open (non-wall) 4-directional neighbors."""
    result = []
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        r, c = row+dr, col+dc
        if maze.in_bounds(r, c) and not maze.is_wall(r, c):
            result.append((r, c))
    return result


def _reconstruct(came_from, start, end):
    path, cur = [], end
    while cur != start:
        path.append(list(cur))
        cur = came_from[cur]
    path.append(list(start))
    path.reverse()
    return path


def _path_cost(maze, path):
    return sum(maze.cost(r, c) for r, c in (tuple(p) for p in path))


def _result(path, visited_order, maze):
    if path is None:
        return {"path": [], "visited": [list(v) for v in visited_order],
                "steps": 0, "total_cost": 0, "explored": len(visited_order)}
    return {
        "path":       path,
        "visited":    [list(v) for v in visited_order],
        "steps":      len(path),
        "total_cost": _path_cost(maze, path),
        "explored":   len(visited_order),
    }


# ---------------------------------------------------------------------------
# 1. BFS — finds shortest path by STEPS (ignores terrain cost)
# ---------------------------------------------------------------------------

def bfs(maze, start=None, end=None):
    start = tuple(start) if start else maze.start
    end   = tuple(end)   if end   else maze.end

    queue     = deque([start])
    came_from = {start: None}
    visited   = []

    while queue:
        cur = queue.popleft()
        visited.append(cur)
        if cur == end:
            return _result(_reconstruct(came_from, start, end), visited, maze)
        for nb in _neighbors(maze, *cur):
            if nb not in came_from:
                came_from[nb] = cur
                queue.append(nb)

    return _result(None, visited, maze)


# ---------------------------------------------------------------------------
# 2. DFS — goes deep first (ignores terrain cost)
# ---------------------------------------------------------------------------

def dfs(maze, start=None, end=None):
    start = tuple(start) if start else maze.start
    end   = tuple(end)   if end   else maze.end

    stack     = [start]
    came_from = {start: None}
    visited   = []

    while stack:
        cur = stack.pop()
        if cur in set(visited):
            continue
        visited.append(cur)
        if cur == end:
            return _result(_reconstruct(came_from, start, end), visited, maze)
        for nb in _neighbors(maze, *cur):
            if nb not in came_from:
                came_from[nb] = cur
                stack.append(nb)

    return _result(None, visited, maze)


# ---------------------------------------------------------------------------
# 3. A* — finds lowest-COST path using terrain weights + Manhattan heuristic
# ---------------------------------------------------------------------------

def astar(maze, start=None, end=None):
    start = tuple(start) if start else maze.start
    end   = tuple(end)   if end   else maze.end

    def h(cell):
        return abs(cell[0]-end[0]) + abs(cell[1]-end[1])

    # heap: (f, g, cell)
    heap      = [(h(start), 0, start)]
    came_from = {start: None}
    g_score   = {start: 0}
    visited   = []

    while heap:
        f, g, cur = heapq.heappop(heap)
        if cur in set(visited):
            continue
        visited.append(cur)
        if cur == end:
            return _result(_reconstruct(came_from, start, end), visited, maze)
        for nb in _neighbors(maze, *cur):
            new_g = g + maze.cost(*nb)       # ← actual terrain cost matters here
            if nb not in g_score or new_g < g_score[nb]:
                g_score[nb]   = new_g
                came_from[nb] = cur
                heapq.heappush(heap, (new_g + h(nb), new_g, nb))

    return _result(None, visited, maze)