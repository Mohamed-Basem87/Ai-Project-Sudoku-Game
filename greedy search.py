board = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
]

def find_empty(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                return row, col
    return None
    
def get_candidates(board, row, col):
    candidates = []

    for num in range(1, 10):
        valid = True

        for i in range(9):
            if board[row][i] == num:
                valid = False

            if board[i][col] == num:
                valid = False

        box_row = (row // 3) * 3
        box_col = (col // 3) * 3

        for r in range(box_row, box_row + 3):
            for c in range(box_col, box_col + 3):
                if board[r][c] == num:
                    valid = False

        if valid:
            candidates.append(num)

    return candidates
    
def greedy_select(board):
    best_cell = None
    min_options = 10

    for row in range(9):
        for col in range(9):

            if board[row][col] == 0:
                candidates = get_candidates(board, row, col)

                if len(candidates) < min_options:
                    min_options = len(candidates)
                    best_cell = (row, col)

    return best_cell
    
def greedy_solve(board):
    cell = greedy_select(board)

    if cell is None:
        return True

    row, col = cell

    candidates = get_candidates(board, row, col)

    for num in candidates:
        board[row][col] = num

        if greedy_solve(board):
            return True

        board[row][col] = 0

    return False
    
if greedy_solve(board):
    print("Sudoku Solved!")
    for row in board:
        print(row)
else:
    print("No Solution Found")