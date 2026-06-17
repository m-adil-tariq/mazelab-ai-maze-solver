"""
maze.py — Weighted Maze data structure

Terrain types and their traversal costs:
    WALL   (-1) — impassable
    GRASS  ( 1) — normal ground
    MUD    ( 5) — slow terrain
    WATER  (10) — very costly

The grid stores terrain codes. Solvers use cost() to get the real movement cost.
"""

import random

# Terrain codes
WALL  = -1
GRASS =  1
MUD   =  5
WATER = 10

TERRAIN_NAMES = {
    WALL:  "wall",
    GRASS: "grass",
    MUD:   "mud",
    WATER: "water",
}

# How often each open terrain appears (weights for random.choices)
TERRAIN_DISTRIBUTION = [
    (GRASS, 65),
    (MUD,   20),
    (WATER, 15),
]
_TERRAIN_POOL    = [t for t, w in TERRAIN_DISTRIBUTION]
_TERRAIN_WEIGHTS = [w for t, w in TERRAIN_DISTRIBUTION]


class Maze:
    def __init__(self, rows, cols):
        self.rows = rows if rows % 2 != 0 else rows + 1
        self.cols = cols if cols % 2 != 0 else cols + 1
        self.grid = [[WALL] * self.cols for _ in range(self.rows)]
        self.start = (1, 1)
        self.end   = (self.rows - 2, self.cols - 2)

    def cost(self, row, col):
        """Return the movement cost into a cell. Returns None for walls."""
        v = self.grid[row][col]
        return None if v == WALL else v

    def is_wall(self, row, col):
        return self.grid[row][col] == WALL

    def in_bounds(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def to_dict(self):
        """Serialize the maze to a JSON-friendly dict for the Flask API."""
        return {
            "rows":  self.rows,
            "cols":  self.cols,
            "grid":  self.grid,
            "start": list(self.start),
            "end":   list(self.end),
            "terrain_names": {str(k): v for k, v in TERRAIN_NAMES.items()},
        }


# ---------------------------------------------------------------------------
# Generator — Recursive Backtracker with weighted terrain assignment
# ---------------------------------------------------------------------------

def generate_maze(rows=21, cols=31):
    """
    Carve a perfect maze then sprinkle weighted terrain on open cells.
    Returns a populated Maze object.
    """
    maze = Maze(rows, cols)

    # --- Phase 1: carve corridors (all cells start as WALL) ---
    start_r, start_c = maze.start
    maze.grid[start_r][start_c] = GRASS

    stack   = [(start_r, start_c)]
    visited = {(start_r, start_c)}

    while stack:
        r, c = stack[-1]
        neighbors = _unvisited_neighbors(maze, r, c, visited)
        if neighbors:
            nr, nc = random.choice(neighbors)
            # carve wall between current and neighbor
            maze.grid[(r + nr) // 2][(c + nc) // 2] = GRASS
            maze.grid[nr][nc] = GRASS
            visited.add((nr, nc))
            stack.append((nr, nc))
        else:
            stack.pop()

    # --- Phase 2: assign weighted terrain to open cells ---
    for r in range(maze.rows):
        for c in range(maze.cols):
            if maze.grid[r][c] != WALL:
                maze.grid[r][c] = random.choices(
                    _TERRAIN_POOL, weights=_TERRAIN_WEIGHTS, k=1
                )[0]

    # Force start and end to be cheap grass
    maze.grid[maze.start[0]][maze.start[1]] = GRASS
    maze.grid[maze.end[0]][maze.end[1]]     = GRASS

    # Phase 3: punch loops so multiple routes exist
    _add_loops(maze, loop_factor=0.18)

    return maze


def _add_loops(maze, loop_factor=0.18):
    """
    Remove a fraction of interior walls that sit between two open cells.
    Creates alternative routes so BFS/DFS/A* can diverge in cost.
    """
    for r in range(1, maze.rows - 1):
        for c in range(1, maze.cols - 1):
            if maze.grid[r][c] == WALL:
                horizontal = (not maze.is_wall(r, c - 1) and not maze.is_wall(r, c + 1))
                vertical   = (not maze.is_wall(r - 1, c) and not maze.is_wall(r + 1, c))
                if (horizontal or vertical) and random.random() < loop_factor:
                    maze.grid[r][c] = random.choices(
                        _TERRAIN_POOL, weights=_TERRAIN_WEIGHTS, k=1
                    )[0]


def _unvisited_neighbors(maze, row, col, visited):
    neighbors = []
    for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        nr, nc = row + dr, col + dc
        if maze.in_bounds(nr, nc) and (nr, nc) not in visited:
            neighbors.append((nr, nc))
    return neighbors