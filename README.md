# AI Sudoku Solver

A 9×9 Sudoku game with a Tkinter interface that solves puzzles using six search algorithms.

## Run

You need Python 3.8 or newer with Tkinter. There are no other packages to install.

```bash
git clone https://github.com/Mohamed-Basem87/Ai-Project-Sudoku-Game.git
cd Ai-Project-Sudoku-Game
python gui.py
```

On Ubuntu/Debian, install Tkinter with `sudo apt install python3-tk` and run `python3 gui.py`.

## Use

1. Pick an algorithm.
2. Click **Load Sample** or **Shuffle**, or type your own digits.
3. Click **Solve**.

Given digits are black and solved digits are blue. Conflicting digits are highlighted in red.

## Algorithms

| Algorithm | How it works |
|---|---|
| Greedy Search | Fills the cell with the fewest options first, and backtracks on dead ends |
| DFS | Explores one branch fully before trying the next |
| BFS | Explores boards level by level |
| UCS | Expands the cheapest board first (each filled cell costs 1) |
| A* | Ranks boards by cost so far plus the number of empty cells |
| Genetic Algorithm | Evolves a population of filled boards to reduce conflicts |

DFS, BFS, UCS and A* all branch on the empty cell with the fewest possible digits.

## Files

| File | Purpose |
|---|---|
| `gui.py` | Interface and solution checking |
| `solver_adapter.py` | Connects the interface to the algorithms |
| `sample_puzzles.py` | Built-in puzzles |
| `greedy_search.py` | Greedy Search |
| `Depth_First_Search.py` | DFS |
| `Breadth_First_Search.py` | BFS |
| `uniform_cost_search.py` | UCS |
| `A_star_algorithm.py` | A* |
| `genetic_search.py` | Genetic Algorithm |

## Known limitations

- The Genetic Algorithm often fails to find a solution, including on the built-in samples.
- BFS, UCS and A* may not finish on empty or nearly empty boards.
- BFS can be slow on hard puzzles.
- Every move costs 1, so UCS behaves like BFS. A* does too, because cost plus empty cells is the same for every board.
