
import random


def get_candidates(board, row, col, size=9, box_size=3):
    candidates = []

    for num in range(1, size + 1):
        valid = True

        for i in range(size):
            if board[row][i] == num or board[i][col] == num:
                valid = False
                break

        if valid:
            box_row = (row // box_size) * box_size
            box_col = (col // box_size) * box_size

            for r in range(box_row, box_row + box_size):
                for c in range(box_col, box_col + box_size):
                    if board[r][c] == num:
                        valid = False
                        break
                if not valid:
                    break

        if valid:
            candidates.append(num)

    return candidates


def greedy_select(board, size=9, box_size=3):
    best_cell = None
    min_options = size + 1

    for row in range(size):
        for col in range(size):
            if board[row][col] == 0:
                candidates = get_candidates(
                    board, row, col, size, box_size
                )

                if len(candidates) < min_options:
                    min_options = len(candidates)
                    best_cell = (row, col)

    return best_cell


def greedy_solve(board, on_event=None):
    size = len(board)
    box_size = int(size ** 0.5)

    cell = greedy_select(board, size, box_size)

    if cell is None:
        return True

    row, col = cell

    if on_event:
        on_event({
            "type": "visit",
            "row": row,
            "col": col
        })

    candidates = get_candidates(board, row, col, size, box_size)
    random.shuffle(candidates)

    for num in candidates:
        board[row][col] = num

        if on_event:
            on_event({
                "type": "place",
                "row": row,
                "col": col,
                "value": num
            })

        if greedy_solve(board, on_event):
            return True

        board[row][col] = 0

        if on_event:
            on_event({
                "type": "undo",
                "row": row,
                "col": col
            })

    return False
