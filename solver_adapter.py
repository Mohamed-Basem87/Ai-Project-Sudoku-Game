import heapq

from A_star_algorithm import a_star_search
from Breadth_First_Search import bfs
from Depth_First_Search import DFS
from genetic_search import genetic_solve
from greedy_search import greedy_solve

DIGITS = set(range(1, 10))


def _get_neighbors(board):
    """Branch only on the empty cell with the fewest possible digits."""
    rows = [set(row) for row in board]
    cols = [set(col) for col in zip(*board)]
    boxes = [set(board[r][c:c + 3] + board[r + 1][c:c + 3] + board[r + 2][c:c + 3])
             for r in (0, 3, 6) for c in (0, 3, 6)]
    options, row, col = min(
        ((DIGITS - rows[r] - cols[c] - boxes[r // 3 * 3 + c // 3], r, c)
         for r in range(9) for c in range(9) if not board[r][c]),
        key=lambda found: len(found[0]),
        default=((), 0, 0),
    )
    neighbors = []
    for digit in sorted(options):
        neighbors.append([line[:] for line in board])
        neighbors[-1][row][col] = digit
    return neighbors


def _is_goal(board):
    return all(0 not in row for row in board)


def _freeze(board):
    return tuple(map(tuple, board))


def _thaw(state):
    return [list(row) for row in state]


def _solve_greedy(board, on_event, settings):
    return board if greedy_solve(board, on_event) else None


def _solve_genetic(board, on_event, settings):
    return genetic_solve(board, on_event=on_event, **(settings or {}))


def _solve_dfs(board, on_event, settings):
    return DFS(board, _get_neighbors, on_event)


def _solve_bfs(board, on_event, settings):
    path, _ = bfs(board, _get_neighbors, _is_goal, on_event)
    return path[-1] if path else None


def _solve_astar(board, on_event, settings):
    def successors(state):
        grid = _thaw(state)
        if on_event:
            on_event({"board": grid})
        return [(_freeze(neighbor), 1) for neighbor in _get_neighbors(grid)]

    path, _ = a_star_search(
        initial_state=_freeze(board),
        goal_test=_is_goal,
        successors=successors,
        heuristic=lambda state: sum(row.count(0) for row in state),
        state_key=lambda state: state,
    )
    return _thaw(path[-1]) if path else None


def _solve_ucs(board, on_event, settings):
    # Each neighbor fills one more cell, so no board can be reached twice.
    frontier = [(0, board)]
    while frontier:
        cost, grid = heapq.heappop(frontier)
        if on_event:
            on_event({"board": grid})
        if _is_goal(grid):
            return grid
        for neighbor in _get_neighbors(grid):
            heapq.heappush(frontier, (cost + 1, neighbor))
    return None


_ALGORITHMS = {
    "Greedy Search": _solve_greedy,
    "Genetic Algorithm": _solve_genetic,
    "DFS": _solve_dfs,
    "BFS": _solve_bfs,
    "A*": _solve_astar,
    "UCS": _solve_ucs,
}


def algorithm_names():
    return list(_ALGORITHMS)


def solve_with(name, board, on_event=None, settings=None):
    if name not in _ALGORITHMS:
        raise ValueError(f"Unknown algorithm: {name}")
    return _ALGORITHMS[name]([row[:] for row in board], on_event, settings)
