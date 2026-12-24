
import random
import math


def get_candidates(board, row, col, size, box_size):
    candidates = []

    for num in range(1, size + 1):
        valid = True

    
        for i in range(size):
            if board[row][i] == num or board[i][col] == num:
                valid = False


        box_row = (row // box_size) * box_size
        box_col = (col // box_size) * box_size

        for r in range(box_row, box_row + box_size):
            for c in range(box_col, box_col + box_size):
                if board[r][c] == num:
                    valid = False

        if valid:
            candidates.append(num)

    return candidates



def greedy_select(board, size, box_size):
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



def input_board():
    size = int(input("Enter Sudoku size: "))
    box_size = math.isqrt(size)

    if size < 4 or box_size * box_size != size:
        print("Invalid size!")
        return input_board()

    board = []

    print("Enter Sudoku (0 for empty cells):")

    for i in range(size):
        while True:
            try:
                user_input = input(f"Row {i+1}: ")

                if " " in user_input:
                    row = list(map(int, user_input.split()))
                else:
                    row = [int(x) for x in user_input]

                if len(row) == size and all(0 <= x <= size for x in row):
                    board.append(row)
                    break

                print("Invalid row! Try again.")

            except ValueError:
                print("Numbers only!")

    return board, size, box_size

def greedy_solve(board, size, box_size):
    cell = greedy_select(board, size, box_size)

    if cell is None:
        return True

    row, col = cell

    candidates = get_candidates(board, row, col, size, box_size)
    random.shuffle(candidates)

    for num in candidates:
        board[row][col] = num

        if greedy_solve(board, size, box_size):
            return True

        board[row][col] = 0

    return False



board, size, box_size = input_board()

if greedy_solve(board, size, box_size):
    print("\nSudoku Solved!")
    for row in board:
        print(row)
else:
    print("No Solution Found")