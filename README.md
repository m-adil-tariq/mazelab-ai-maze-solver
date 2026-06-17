# MazeLab — Weighted Terrain Pathfinding Visualizer

An interactive comparison of three fundamental AI search algorithms — **BFS**, **DFS**, and **A\*** — solving the same procedurally generated maze with weighted terrain costs. Built for the Introduction to AI Lab course.

Unlike typical pathfinding demos that use uniform-cost mazes (where every algorithm produces an identical result), MazeLab assigns distinct movement costs to different terrain types. This forces BFS, DFS, and A* to genuinely diverge — and that divergence is animated live in the browser.

<img width="840" height="453" alt="demo_NJY3H6WJ" src="https://github.com/user-attachments/assets/1e0c48af-1e5a-4eb8-99bf-b4f449247237" />

**Please wait a few seconds, the demo GIF is loading...**

---

## Why This Project Is Different

Most student pathfinding projects use hardcoded or uniform-cost mazes, making algorithm comparison meaningless since every solver finds the same path. MazeLab solves this with:

- **Procedural generation** — a new maze every run, via the Recursive Backtracker algorithm
- **Weighted terrain** — Grass, Mud, and Water cells carry different traversal costs
- **Loop injection** — extra routes are carved so algorithms actually have choices to make
- **Live animation** — the exploration frontier and final path are rendered step by step, not dumped as a static result

---

## How It Works

### Maze Generation (`maze.py`)
The grid starts as all walls. An iterative, stack-based Recursive Backtracker carves corridors by moving in steps of two, guaranteeing a fully connected perfect maze. Terrain is then assigned to every open cell using a weighted random distribution:

| Terrain | Cost | Probability |
|---|---|---|
| Grass | 1 | 65% |
| Mud | 5 | 20% |
| Water | 10 | 15% |

A loop-injection pass then removes ~18% of eligible interior walls, creating alternative routes — without this step, all three solvers would be forced down a single path and produce identical results.

### Solvers (`solvers.py`)

- **BFS** — FIFO queue, guarantees the fewest-step path, completely ignores terrain cost
- **DFS** — LIFO stack, finds *a* valid path with no optimality guarantee; explores far fewer cells but inconsistently
- **A\*** — min-heap priority queue using actual terrain cost as `g(n)` and Manhattan distance as the heuristic `h(n)`. Admissible and consistent, guaranteeing the cheapest path

All three solvers share a common neighbor-lookup and path-reconstruction helper, and return a uniform result format: path, visited cells in order, step count, total terrain cost, and cells explored.

### Backend (`app.py`)
A Flask REST API with three endpoints:

| Endpoint | Method | Description |
|---|---|---|
| `/api/maze` | GET | Generates a new maze (`?rows=N&cols=M`) |
| `/api/solve` | POST | Runs one solver, returns timed result |
| `/api/solve-all` | POST | Runs BFS, DFS, and A* sequentially, returns all three |

Flask-CORS is enabled globally, and Flask serves the frontend directly from the `static/` folder — no separate web server needed.

### Frontend (`static/index.html`)
A single HTML file with embedded CSS/JS. Fetches the maze on load, renders terrain by color (Grass = green, Mud = brown, Water = blue, Walls = near-black), and animates the search frontier and solution path frame by frame via `requestAnimationFrame`. Includes a sidebar with Controls, Stats (with a comparison table for Run All Three), and a clickable solve History.

---

## Key Result

A* consistently finds the lowest terrain cost. BFS finds the fewest steps but ignores cost entirely, often crossing expensive Water and Mud. DFS explores far fewer cells than the other two, but with no consistency — it gets lucky on some mazes and unlucky on others.

| Algorithm | Steps | Terrain Cost | Cells Explored |
|---|---|---|---|
| BFS | 45–65 | 150–250 | 280–380 |
| DFS | 55–90 | 180–320 | 55–110 |
| A* | 48–70 | 120–190 | 160–280 |

*(Representative ranges from a 21×31 maze with loop injection enabled.)*

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3 |
| Web Framework | Flask 3 |
| CORS | Flask-CORS |
| Frontend | HTML5, CSS3, Vanilla JS |
| Rendering | HTML5 Canvas API |
| Core libraries | `heapq`, `collections`, `time`, `random` |

---

## Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone the repo
git clone https://github.com/your-username/mazelab.git
cd mazelab

# Create a virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install flask flask-cors
```

### Run

```bash
python app.py
```

Then open `http://localhost:5000` in your browser. The maze loads automatically.

---

## Project Structure

```
mazelab/
├── app.py              # Flask REST API
├── maze.py             # Maze class, generation, terrain assignment
├── solvers.py          # BFS, DFS, A* implementations
├── static/
│   └── index.html      # Frontend — Canvas rendering, animation, UI
├── requirements.txt
├── MazeLab-Documentation.pdf
└── README.md
```

---

## Edge Cases Handled

- Maze dimensions are clamped to odd values regardless of input (required by the generation algorithm)
- Start and end on adjacent cells return a valid one-step path
- Setting loop factor to zero makes all three solvers find the identical path — confirming loops are the actual source of divergence
- Verified correctness on mazes from 11×11 up to 41×51

---

## Future Enhancements

- Bidirectional BFS to roughly halve explored area on open maps
- Dijkstra's algorithm alongside A* to isolate the exact benefit of the heuristic
- A scaling experiment plotting cost and explored cells against maze size across many runs
- User-drawn walls and a terrain painting editor
- Diagonal movement with a Euclidean heuristic
- Persistent solve history via browser storage or a lightweight database

---


Full project writeup: [`MazeLab-Documentation.pdf`](MazeLab-Documentation.pdf)
