# Project Report: Ai-Project-Sudoku-Game

## 1. Executive Summary

Despite the repository name, the current working tree contains **no Sudoku code**. It has two small AI-course exercises:

| File | Lines | Type | Status |
|---|---|---|---|
| `Depth_First_Search.py` | 30 | DFS over a hard-coded 6-node graph | Runs standalone, prints a result on import |
| `genetic_search.py` | 106 | Generic genetic-algorithm framework (no concrete problem) | Pure function library, no side effects |
| `greedy search.py` | 87 | **Deleted from working tree**; history-only Sudoku backtracking/MRV solver | Recoverable from commit `5f66705` |
| `README.md` | 23 | **Deleted from working tree**; history-only | Says "Neither file solves sudoku" |

**Implication for the GUI:** you must build a Sudoku model layer yourself. `genetic_search.py` provides reusable GA primitives you can drive from a GUI. The deleted greedy solver is the only real Sudoku logic in git history and is worth restoring as a reference/backup solver. `Depth_First_Search.py` is a graph demo with no connection to Sudoku.

**Environment:** Python 3.14.7. `PySide6 6.12.1`, `customtkinter 6.0.0`, `Pillow`, `numpy` are already installed. No `requirements.txt`, no tests, no package structure.

---

## 2. Repository Inventory & History

Current tracked files:
- `Depth_First_Search.py`
- `genetic_search.py`

Git log (newest first):
```
cf0df37 Delete greedy search.py
5f66705 Add files via upload        (re-added greedy search.py)
18f53ad Delete greedy search.py
221721b Add files via upload        (added greedy search.py)
d80427c Remove project README
2aa37a2 Add README describing the committed code
8d85726 Add Depth First Search
c0d4557 Genetic Seach Algorithm
```
Only local commits; no branches or tags. To restore the deleted solver:
```powershell
git show 5f66705:"greedy search.py" > "greedy_search.py"
```
Note the original filename contains a space, which makes normal `import` impossible.

---

## 3. `Depth_First_Search.py` — Detailed Analysis

### Data structure
Module-level dict `graph` (`Depth_First_Search.py:1-8`), adjacency list with string nodes:

| Node | Neighbors |
|---|---|
| S | A, B, D |
| A | C |
| B | D |
| C | D, G |
| D | G |
| G | (implicitly none; missing key handled by `.get(node, [])`) |

### Function
`DFS(graph, start, goal)` → `list[str] | None` (`Depth_First_Search.py:10-26`)

- `visited = []` — track of popped nodes (list, O(n) lookups).
- `frointer = [[start]]` — misspelled "frontier"; stack of full paths.
- Loop: pop last path (LIFO), `node = path[-1]`; skip if already visited; mark visited; if `node == goal` return `path`.
- Else push `path.copy() + [node2]` for each neighbor in `reversed(adjacent_nodes)`, so the first-listed neighbor is popped first.
- Returns `None` implicitly if unreachable.
- Nodes are only checked for visited on pop, so duplicate paths can sit on the stack simultaneously.

### Actual behavior
Top-level code (`Depth_First_Search.py:29-30`) executes on import **and** on run:
```
Solution is :  ['S', 'A', 'C', 'D', 'G']
```
Path is `S → A → C → D → G`, not `S → A → C → G`, because at `C` neighbors `[D, G]` are reversed to push `G` then `D`; `D` is popped first and reaches `G` through `D`.

### GUI relevance
- Not Sudoku-related: a fixed demo graph. Best used as a small "DFS path visualizer" tab or omitted.
- **Import side effect:** importing prints to stdout. Refactor lines 29–30 under `if __name__ == "__main__":` before importing from GUI code.
- `graph` is mutable and `DFS()` accepts any passed dict, so a GUI graph editor could pass its own graph. Signature contract: values are lists of hashable node names, `graph.get` must exist (any `dict` works).

---

## 4. `genetic_search.py` — Detailed Analysis

Pure library: imports `random`, `copy.deepcopy`; defines six functions; **no top-level execution**. No Sudoku-specific code, no RNG seeding, no class/state.

### Function reference

| Function | Lines | Signature | Returns | Notes |
|---|---|---|---|---|
| `create_population` | 5–8 | `(candidate_factory, population_size)` | `list[candidate]` | Calls factory `population_size` times independently. Raises `ValueError` if size < 1. |
| `evaluate_population` | 11–12 | `(population, fitness_fn)` | `list[(score, candidate)]` | Calls `fitness_fn` once per candidate. |
| `get_score` | 15–16 | `(contestant)` | `score` | `contestant[0]`. |
| `select_parents` | 19–31 | `(scored_population, maximize)` | `(best_idx, second_idx)` | Sorts all indices by score descending (`maximize=True`) or ascending; returns indices of the top two. Needs ≥ 2 scored candidates; ties resolved by original order. |
| `make_child` | 34–38 | `(parent_a, parent_b, crossover_fn, mutation_fn, mutation_rate)` | `candidate` | `child = crossover_fn(a, b)`; with probability `mutation_rate` calls `child = mutation_fn(child)` (at most once). Uses global `random`. |
| `evolve_population` | 41–70 | `(scored_population, population_size, crossover_fn, mutation_fn, mutation_rate, maximize)` | `list[candidate]` of same size | Selects top two; deep-copies every **non-parent** as survivors; deep-copies the two parents and appends **two children** from them. Parents themselves do **not** survive. Validates size ≥ 2 and length match. |
| `genetic_search` | 73–106 | `(candidate_factory, fitness_fn, crossover_fn, mutation_fn, population_size=50, generations=100, mutation_rate=0.1, maximize=True)` | `(score, candidate)` tuple of best final individual | Validates: generations ≥ 0, population_size ≥ 2, `0 ≤ mutation_rate ≤ 1`. Loop: create → for each generation evaluate then evolve → after loop evaluate final population and return max/min tuple. |

### Call flow
```
genetic_search
 ├─ create_population(candidate_factory, N)
 └─ repeat `generations` times:
     ├─ evaluate_population(pop, fitness_fn)   -> [(score, candidate)]
     └─ evolve_population(...)
         ├─ select_parents(scored, maximize)   -> (i, j)
         ├─ deepcopy survivors (all except i, j)
         ├─ deepcopy parents i, j
         └─ 2× make_child(parent_a, parent_b, crossover_fn, mutation_fn, mutation_rate)
```

### Caller contracts (must be satisfied by GUI/Sudoku layer)
- `candidate_factory()` → a new candidate object (must be `deepcopy`-able).
- `fitness_fn(candidate)` → numeric score, comparable across candidates.
- `crossover_fn(parent_a, parent_b)` → new child candidate. Parents are already deep-copied by `evolve_population`, so mutating them inside is safe.
- `mutation_fn(candidate)` → returns the mutated candidate; **return value is used** (`make_child:37`), so either mutate in place and return it, or return a new object.
- The candidate representation is never inspected by the framework: any shape works (e.g., 9×9 `list[list[int]]` is fine).

### Important behavioral gotchas for the GUI
1. **No elitism preservation:** the two best individuals are removed and replaced by two children; if children are worse, the next generation's best can regress. `genetic_search` returns the best of the *final* population, not the best ever seen. To show a monotonic "best fitness" keep an external best-ever tracker.
2. **Blocking:** `genetic_search` runs all generations internally and calls nothing between them. It cannot report live progress. For per-generation UI updates, bypass it and run your own loop with `create_population` / `evaluate_population` / `evolve_population` (all importable and side-effect-free), or run `genetic_search` in a worker thread/process for final-result-only use.
3. **Return shape:** best result is `(score, candidate)` — unpack it; don't treat it as the candidate alone.
4. **Reproducibility:** no seed parameter; call `random.seed(...)` before starting if needed.
5. **Strict validation:** `ValueError` for `population_size < 2` (including `evolve_population`), `generations < 0`, `mutation_rate` outside `[0, 1]`. Validate in the UI and catch exceptions.
6. **Edge case `generations=0`:** returns best of the initial population.
7. **Edge case `population_size=2`:** next generation consists solely of two children.
8. **Performance:** every generation deep-copies survivors and parents; for 81-cell candidates and typical sizes (20–200) this is acceptable but noticeable in pure Python at very large populations/generations.
9. **No stop/pause hooks:** to support Cancel, either use a custom loop with a flag checked each generation, or terminate the worker process.

### Minimal usage example (for testing the engine)
```python
from genetic_search import genetic_search, evaluate_population, evolve_population, create_population
import random

random.seed(1)
target = "hello"

def factory():
    return "".join(random.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(5))

def fitness(s):
    return sum(a == b for a, b in zip(s, target))

def crossover(a, b):
    i = random.randint(0, len(a) - 1)
    return a[:i] + b[i:]

def mutate(s):
    s = list(s)
    s[random.randrange(len(s))] = random.choice("abcdefghijklmnopqrstuvwxyz")
    return "".join(s)

score, best = genetic_search(
    factory, fitness, crossover, mutate,
    population_size=50, generations=100,
)
```

---

## 5. Deleted `greedy search.py` (Recoverable Sudoku Logic)

Only in git history (commit `5f66705`, removed in `cf0df37`). 87 lines, pure stdlib:

- `board` (lines 1–11): hard-coded classic 9×9 Sudoku as nested lists; **`0` = empty cell**, digits `1–9` = values.
- `find_empty(board)` (13–18): first empty cell in row-major order, or `None`.
- `get_candidates(board, row, col)` (20–44): tests 1–9 against row, column, and 3×3 box; returns list of valid digits. Correctness: all three constraints checked; box origin `(row // 3) * 3`, `(col // 3) * 3`.
- `greedy_select(board)` (46–61): scans empty cells, returns `(row, col)` with the **fewest candidates** (MRV heuristic); returns `None` when no empty cells remain. A cell with 0 candidates is returned immediately as best cell.
- `greedy_solve(board)` (63–80): recursive backtracking. Despite the name, it is **MRV-ordered backtracking**, not a non-backtracking greedy search. Mutates `board` in place; returns `True` when solved, `False` on failure. On failure it restores tried cells to `0`, so the input board is left unchanged if unsolvable.
- Top-level (82–87): runs solver on the hard-coded board and prints `Sudoku Solved!` + rows, or `No Solution Found`. No `__main__` guard — importing prints/executes; refactor before GUI reuse.

This file is the natural base for a GUI's deterministic `solve(puzzle)` feature. Its helpers (`find_empty`, `get_candidates`, `greedy_select`, `greedy_solve`) are all clean, reusable functions once the top-level block is guarded/removed.

---

## 6. Gap Analysis: What a Sudoku GUI Needs That Does Not Exist

| Need | Current state | Action required |
|---|---|---|
| Sudoku grid model (parse, copy, check givens) | Only in deleted `greedy search.py` | Restore/rewrite in new `sudoku_core.py` |
| Puzzle validation + conflict detection | Absent | Implement (rows/cols/boxes) |
| Deterministic solver | Deleted greedy/MRV solver | Restore from git, strip side effects |
| GA candidate factory for Sudoku | Absent | Implement (e.g., 81-cell grid respecting givens, values 1–9) |
| GA fitness function | Absent | Implement (lower conflicts is better) |
| GA crossover | Absent | Implement (e.g., per-row / per-3×3-box mixing, then restore givens) |
| GA mutation | Absent | Implement (random cell change; never touch givens; either mutate+return or return copy) |
| Generation-by-generation progress | `genetic_search` only returns the end result | Write own loop using primitives, or worker thread for final result only |
| Cancellation / pause | None | Custom loop + stop flag (worker thread) or process kill |
| DFS graph demo integration | Fixed graph, prints on import | Optional "graph visualizer" tab; guard top-level code |
| Tests / requirements file | None | Add at minimum manual/automated sanity tests; pin PySide6 if used |

---

## 7. Recommended GUI Architecture

Given the installed packages, **PySide6** (Qt) or **customtkinter** are both viable; PySide6 is better for threading, layout, and custom widgets.

### Suggested layers
```
ui/                 (PySide6 widgets: grid, controls, progress, log)
  main_window.py
  grid_widget.py
  worker.py         (QThread/QObject worker; signals: progress, finished, error, log)
core/
  sudoku_core.py    (parse, validate, peers, conflicts, givens mask)
  solvers.py        (backtracking/MRV solver; GA adapter functions)
  ga_runner.py      (step-wise GA loop with callback/stop flag)
genetic_search.py   (existing engine, imported as-is)
Depth_First_Search.py (optionally guarded, demo tab only)
```

### Data model recommendation
- Represent a puzzle as a 9×9 `list[list[int]]`, `0` for empty (matches deleted solver).
- Track a boolean 9×9 `givens` mask (or separate immutable initial board) so crossover/mutation/fitness never alter clues.
- Candidate objects = nested lists; they support `deepcopy` (required by engine).

### GA adapters (contract mapping)
- `candidate_factory()`: create 9×9 grid filled with random 1–9 (or row-wise/box-wise permutations for faster convergence), then overwrite givens. Return `list[list[int]]`.
- `fitness_fn(candidate)`: return number of conflicting pairs (rows, columns, boxes) counting only non-given cells if desired → **minimize** (`maximize=False`), or `81 - conflicts` → maximize. Lower-conflict fitness is easier to explain in UI; remember the engine's only difference between maximize/minimize is sort order and final `max`/`min`.
- `crossover_fn(parent_a, parent_b)`: e.g., copy child row/box-wise from parents, then restore givens; return new grid. Must not assume parents are disposable (they're already deep-copied, safe either way).
- `mutation_fn(candidate)`: mutate in place (or copy), change one or more random non-given cells to a random value 1–9, restore givens, and **return the candidate**.

### Live progress without rewriting the engine
Use the primitives in a worker thread:
```python
pop = create_population(factory, n)
best_ever = None
for gen in range(gens):
    scored = evaluate_population(pop, fitness)
    best = max(scored, key=get_score)          # or min if maximize=False
    if best_ever is None or best[0] > best_ever[0]:
        best_ever = best
    emit_progress(gen, best[0], best[1])       # update grid + chart/label
    if stop_flag.is_set():
        break
    pop = evolve_population(scored, n, crossover, mutation, rate, maximize)
```
- Run this in a `QThread`/worker object and communicate via Qt signals (do not update widgets directly from the thread). Emitting the grid copy each generation lets the GUI animate improvement.
- Alternatively, run `genetic_search(...)` itself in the worker for a simple "run then show result" flow.
- Remember `genetic_search` returns `(score, candidate)`; if you track per-generation best for display, keep best-ever separately because of the no-elitism regression noted above.

### Suggested UI components
1. **Grid view** — 9×9 cells with bold 3×3 separators; given cells styled differently (e.g., bold/dark), editable/selected cell highlight; conflict cells highlighted in red.
2. **Input controls** — load sample/preset puzzles, edit cells, clear, validate puzzle, optionally generate/import.
3. **Algorithm selector** —
   - `Genetic Algorithm` (parameters: population size ≥ 2, generations ≥ 0, mutation rate 0–1, maximize/minimize) with Start/Cancel.
   - `Backtracking (MRV)` from restored greedy solver: near-instant deterministic solve, optionally animate step-by-step.
   - `DFS demo` (optional): small graph drawing for the fixed graph or user-defined nodes/edges; guard import side effects.
4. **Progress panel** — current generation / total, best score, best-ever score, elapsed time, mutation rate; disable Start while running.
5. **Log panel** — errors from `ValueError` validation, solver messages, per-generation summaries.
6. **Result handling** — on GA completion, show returned candidate grid and score; report "solved" only when zero conflicts AND all cells filled AND givens preserved.

### Refactors needed before wiring the UI
- Add `if __name__ == "__main__":` around `Depth_First_Search.py:29-30` and the restored greedy solver's top-level run block so importing doesn't print or run anything.
- Rename restored `greedy search.py` → `greedy_search.py` (no spaces) if importing.
- Consider `random.seed()` control in UI for reproducible runs.
- Wrap calls in `try/except ValueError` and validate controls (`population_size >= 2`, `0 <= mutation_rate <= 1`, `generations >= 0`, non-empty population).
- For cancellation, the existing `genetic_search()` has no hook — use the custom loop or a subprocess if using it directly.

---

## 8. Quick Verification Checklist for the GUI Build

- `import genetic_search` produces no output or side effects (confirmed).
- `DFS(graph, "S", "G")` returns `['S', 'A', 'C', 'D', 'G']`; returns `None` for unreachable goal.
- `genetic_search` returns `(score, candidate)`; validate error cases throw `ValueError` as listed.
- GA candidate grid has `deepcopy` support and mutation returns a value.
- Givens are preserved after crossover, mutation, and final output.
- UI remains responsive during GA run; Cancel stops within one generation.
- Solved grid passes independent Sudoku validation (rows/columns/boxes each contain 1–9).
