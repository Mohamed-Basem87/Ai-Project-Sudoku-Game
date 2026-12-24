import random
import threading
import time
import tkinter as tk
from tkinter import ttk

from sample_puzzles import SAMPLE_PUZZLES, get_sample_puzzle
from solver_adapter import algorithm_names, solve_with

GA = "Genetic Algorithm"
NO_STATS = dict(steps=0, visited=0, generation=0,
                best_fitness=None, best_board=None)
CELLS = [(r, c) for r in range(9) for c in range(9)]
UNITS = (
    [[(r, c) for c in range(9)] for r in range(9)]
    + [[(r, c) for r in range(9)] for c in range(9)]
    + [[(r, c) for r in range(top, top + 3) for c in range(left, left + 3)]
       for top in (0, 3, 6) for left in (0, 3, 6)]
)
COLORS = {  # background, text
    "normal": ("#ffffff", "#111111"),
    "given": ("#eceff1", "#111111"),
    "answer": ("#ffffff", "#1565c0"),
    "conflict": ("#ffd6d6", "#b00020"),
}


def is_board(board):
    return (isinstance(board, list) and len(board) == 9
            and all(isinstance(row, list) and len(row) == 9 for row in board))


def find_conflicts(board):
    conflicts = set()
    for unit in UNITS:
        values = [board[r][c] for r, c in unit]
        conflicts.update(cell for cell, value in zip(unit, values)
                         if value and values.count(value) > 1)
    return conflicts


def is_valid_solution(board, original):
    return (is_board(board)
            and all(type(board[r][c]) is int
                    and original[r][c] in (0, board[r][c]) for r, c in CELLS)
            and all({board[r][c] for r, c in unit} == set(range(1, 10))
                    for unit in UNITS))


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.puzzle = None
        self.current = None
        root.title("Sudoku Solver")
        main = ttk.Frame(root, padding=16)
        main.pack()

        top = ttk.Frame(main)
        top.grid(row=0, sticky="ew")
        ttk.Label(top, text="Algorithm:").pack(side="left")
        names = list(algorithm_names())
        self.algorithm = names[0] if names else ""
        self.combo = ttk.Combobox(top, values=names, state="readonly")
        self.combo.set(self.algorithm)
        self.combo.pack(side="left", padx=(6, 16))
        self.combo.bind("<<ComboboxSelected>>", self.change_algorithm)
        self.buttons = []
        for text, command in (("Load Sample", self.load_sample),
                              ("Shuffle", self.shuffle), ("Clear", self.clear)):
            self.buttons.append(ttk.Button(top, text=text, command=command))
            self.buttons[-1].pack(side="left", padx=2)

        self.ga_settings = ttk.Frame(main)
        self.ga_settings.grid(row=1, sticky="w", pady=(12, 0))
        self.ga_inputs = []
        for text, low, high, step, default in (
            ("Population size:", 0, 1000, 1, 100),
            ("Max generations:", 0, 10000, 1, 500),
            ("Mutation rate:", -1.0, 2.0, 0.05, 0.1),
        ):
            ttk.Label(self.ga_settings, text=text).pack(side="left")
            box = ttk.Spinbox(self.ga_settings, from_=low, to=high,
                              increment=step, width=7)
            box.set(default)
            box.pack(side="left", padx=(4, 12))
            self.ga_inputs.append(box)

        grid = tk.Frame(main, bg="#263238")
        grid.grid(row=2, pady=12)
        for i in range(9):
            grid.rowconfigure(i, minsize=50)
            grid.columnconfigure(i, minsize=50)
        validate = (root.register(self.validate_cell), "%d", "%P")
        self.values, self.cells = {}, {}
        for r, c in CELLS:
            self.values[r, c] = tk.StringVar()
            cell = tk.Entry(grid, textvariable=self.values[r, c], width=1,
                            justify="center", bd=0, highlightthickness=0,
                            validate="key", validatecommand=validate)
            cell.grid(row=r, column=c, sticky="nsew",
                      padx=(3 if c == 0 else 1, 3 if c % 3 == 2 else 1),
                      pady=(3 if r == 0 else 1, 3 if r % 3 == 2 else 1))
            cell.bind("<FocusIn>", lambda e: e.widget.after_idle(
                e.widget.select_range, 0, "end"))
            self.cells[r, c] = cell

        self.stats = ttk.Label(main)
        self.stats.grid(row=3)

        bottom = ttk.Frame(main)
        bottom.grid(row=4, sticky="ew", pady=(12, 0))
        self.buttons.append(ttk.Button(bottom, text="Solve", command=self.solve))
        self.buttons[-1].pack(side="left")
        self.status = ttk.Label(bottom)
        self.status.pack(side="left", padx=16)

        self.reset()
        self.show_ga_settings()

    def paint(self, r, c, kind):
        background, foreground = COLORS[kind]
        weight = "bold" if kind in ("given", "answer") else "normal"
        self.cells[r, c].config(bg=background, readonlybackground=background,
                                fg=foreground, font=("Segoe UI", 18, weight))

    def settle(self):
        for r, c in CELLS:
            if self.puzzle and self.puzzle[r][c]:
                self.paint(r, c, "given")
            else:
                self.paint(r, c, "answer" if self.values[r, c].get() else "normal")

    def fill(self, board):
        for r, c in CELLS:
            self.values[r, c].set(board[r][c] or "")

    def show_stats(self, stats=NO_STATS, elapsed=0.0):
        if self.algorithm == GA:
            best = stats["best_fitness"]
            parts = [
                f"Generation: {stats['generation']} / {self.ga_inputs[1].get()}",
                f"Best conflicts: {'-' if best is None else best}"]
        else:
            parts = [f"Steps: {stats['steps']}", f"Visited: {stats['visited']}"]
        self.stats.config(text="      ".join(parts + [f"Time: {elapsed:.3f} s"]))

    def show_ga_settings(self):
        if self.algorithm == GA:
            self.ga_settings.grid()
        else:
            self.ga_settings.grid_remove()

    def set_solving(self, solving):
        state = "disabled" if solving else "normal"
        for widget in self.buttons + self.ga_inputs:
            widget.config(state=state)
        self.combo.config(state="disabled" if solving else "readonly")
        for cell in self.cells.values():
            cell.config(state="readonly" if solving else "normal")

    def reset(self):
        self.puzzle = None
        self.show_stats()
        for r, c in CELLS:
            self.paint(r, c, "normal")
        self.status.config(text="Ready")

    def validate_cell(self, action, text):
        if action == "-1":
            return True
        if len(text) > 1 or text not in "123456789":
            return False
        self.root.after_idle(self.on_edit)
        return True

    def on_edit(self):
        self.current = None
        self.reset()

    def change_algorithm(self, _event):
        if self.combo.get() == self.algorithm:
            return
        self.algorithm = self.combo.get()
        if self.puzzle:
            self.fill(self.puzzle)
        self.reset()
        self.show_ga_settings()

    def load_sample(self, index=0):
        self.current = index
        self.fill(get_sample_puzzle(index))
        self.root.focus_set()
        self.reset()

    def shuffle(self):
        indexes = range(len(SAMPLE_PUZZLES))
        others = [i for i in indexes if i != self.current]
        self.load_sample(random.choice(others or indexes))

    def clear(self):
        self.current = None
        self.fill([[0] * 9 for _ in range(9)])
        self.root.focus_set()
        self.reset()

    def ga_settings_values(self):
        try:
            population = int(self.ga_inputs[0].get())
            generations = int(self.ga_inputs[1].get())
            mutation = round(float(self.ga_inputs[2].get()), 2)
        except ValueError:
            raise ValueError("Enter a number in every field.") from None
        if population < 2:
            raise ValueError("Population size must be at least 2.")
        if generations < 1:
            raise ValueError("Max generations must be at least 1.")
        if not 0 <= mutation <= 1:
            raise ValueError("Mutation rate must be between 0 and 1.")
        if population > 1000 or generations > 10000:
            raise ValueError("Population or generation count is too large.")
        return dict(population_size=population, max_generations=generations,
                    mutation_rate=mutation)

    def solve(self):
        if self.puzzle:
            self.fill(self.puzzle)
        board = [[int(self.values[r, c].get() or 0) for c in range(9)]
                 for r in range(9)]
        self.reset()

        if not self.algorithm:
            self.status.config(text="No solver available")
            return
        if conflicts := find_conflicts(board):
            for r, c in conflicts:
                self.paint(r, c, "conflict")
            self.status.config(text="Invalid puzzle")
            return
        args = []
        if self.algorithm == GA:
            try:
                args.append(self.ga_settings_values())
            except ValueError as error:
                self.status.config(text=f"Invalid GA settings: {error}")
                return

        self.puzzle = [row[:] for row in board]
        self.settle()
        self.root.focus_set()
        self.status.config(text="Solving...")
        self.set_solving(True)
        threading.Thread(target=self.run_solver, daemon=True,
                         args=(self.algorithm, board, args)).start()

    def run_solver(self, algorithm, board, args):
        stats = dict(NO_STATS)
        previous = [row[:] for row in board]

        def record(event):
            nonlocal previous
            if not isinstance(event, dict):
                return
            if "board" in event:
                state = event["board"]
                if is_board(state):
                    stats["visited"] += 1
                    stats["steps"] += sum(previous[r][c] != state[r][c]
                                          for r, c in CELLS)
                    previous = [row[:] for row in state]
                return

            kind = event.get("type")
            stats["visited"] += kind == "visit"
            stats["steps"] += kind in ("place", "undo")

            if "generation" in event:
                if type(event["generation"]) is int:
                    stats["generation"] = event["generation"]
                fitness = event.get("best_fitness")
                best = stats["best_fitness"]
                if type(fitness) is int and (best is None or fitness < best):
                    stats["best_fitness"] = fitness
                    if is_board(event.get("best_board")):
                        stats["best_board"] = [r[:] for r in event["best_board"]]

        start = time.perf_counter()
        result = error = None
        try:
            result = solve_with(algorithm, board, record, *args)
        except Exception as exception:
            error = str(exception)
        elapsed = time.perf_counter() - start
        self.root.after(0, self.finish, result, error, stats, elapsed)

    def finish(self, result, error, stats, elapsed):
        self.set_solving(False)
        if error is not None:
            message = f"Solver error: {error}"
        elif result is None:
            self.fill(stats["best_board"] or self.puzzle)
            message = "No solution found"
        elif is_valid_solution(result, self.puzzle):
            stats["best_fitness"] = 0
            self.fill(result)
            message = "Solved"
        else:
            message = "Solver returned an invalid board"
        if error is None:
            self.show_stats(stats, elapsed)
        self.settle()
        self.status.config(text=message)


def main():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
