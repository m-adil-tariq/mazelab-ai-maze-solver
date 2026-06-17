"""
app.py — Flask API backend

Endpoints:
    GET  /api/maze?rows=21&cols=31   -> generate a new maze
    POST /api/solve                  -> solve with one algorithm + timing
    POST /api/solve-all              -> run all three algos, return comparison
    GET  /                           -> serves index.html
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import time

from maze import generate_maze
from solvers import bfs, dfs, astar

app = Flask(__name__, static_folder="static")
CORS(app)

_current_maze = None


@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/maze", methods=["GET"])
def new_maze():
    global _current_maze
    rows = int(request.args.get("rows", 21))
    cols = int(request.args.get("cols", 31))
    rows = max(11, min(rows, 51))
    cols = max(11, min(cols, 61))
    _current_maze = generate_maze(rows, cols)
    return jsonify(_current_maze.to_dict())


def _run_timed(solver_fn, maze, start, end):
    t0 = time.perf_counter()
    result = solver_fn(maze, start=start, end=end)
    result["time_ms"] = round((time.perf_counter() - t0) * 1000, 4)
    return result


@app.route("/api/solve", methods=["POST"])
def solve():
    global _current_maze
    if _current_maze is None:
        return jsonify({"error": "No maze generated yet"}), 400

    data      = request.get_json()
    algorithm = data.get("algorithm", "astar")
    start     = data.get("start")
    end       = data.get("end")

    solver_map = {"bfs": bfs, "dfs": dfs, "astar": astar}
    solver = solver_map.get(algorithm)
    if solver is None:
        return jsonify({"error": f"Unknown algorithm: {algorithm}"}), 400

    result = _run_timed(solver, _current_maze, start, end)
    result["algorithm"] = algorithm
    return jsonify(result)


@app.route("/api/solve-all", methods=["POST"])
def solve_all():
    global _current_maze
    if _current_maze is None:
        return jsonify({"error": "No maze generated yet"}), 400

    data  = request.get_json()
    start = data.get("start")
    end   = data.get("end")

    solvers = [("bfs", bfs), ("dfs", dfs), ("astar", astar)]
    results = []
    for name, fn in solvers:
        r = _run_timed(fn, _current_maze, start, end)
        r["algorithm"] = name
        results.append(r)

    return jsonify(results)


if __name__ == "__main__":
    print("=" * 45)
    print("  Weighted Maze - running at http://localhost:5000")
    print("=" * 45)
    app.run(debug=True, port=5000)