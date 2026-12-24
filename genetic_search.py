import random
from copy import deepcopy

def count_conflicts(board):
    conflicts = 0

    # Rows and columns
    for i in range(9):
        row = [x for x in board[i] if x != 0]
        col = [board[r][i] for r in range(9) if board[r][i] != 0]

        conflicts += len(row) - len(set(row))
        conflicts += len(col) - len(set(col))

    # 3x3 boxes
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = [
                board[r][c]
                for r in range(br, br + 3)
                for c in range(bc, bc + 3)
                if board[r][c] != 0
            ]
            conflicts += len(box) - len(set(box))

    return conflicts

def is_valid_solution(board, puzzle):
    for r in range(9):
        for c in range(9):
            if not 1 <= board[r][c] <= 9:
                return False
            if puzzle[r][c] != 0 and board[r][c] != puzzle[r][c]:
                return False

    return count_conflicts(board) == 0

def create_candidate(puzzle):
    return [
        [
            puzzle[r][c] if puzzle[r][c] != 0 else random.randint(1, 9)
            for c in range(9)
        ]
        for r in range(9)
    ]

def crossover(parent_a, parent_b, puzzle):
    child = []

    for r in range(9):
        parent = random.choice([parent_a, parent_b])
        row = [
            puzzle[r][c] if puzzle[r][c] != 0 else parent[r][c]
            for c in range(9)
        ]
        child.append(row)

    return child

def mutate(board, puzzle):
    empty_cells = [
        (r, c)
        for r in range(9)
        for c in range(9)
        if puzzle[r][c] == 0
    ]

    if empty_cells:
        r, c = random.choice(empty_cells)
        board[r][c] = random.randint(1, 9)
    return board

def genetic_solve(
    puzzle,
    population_size=100,
    max_generations=500,
    mutation_rate=0.1,
    on_event=None,
):
    population = [
        create_candidate(puzzle) for _ in range(population_size)
    ]

    elite_count = max(1, population_size // 10)
    best_board = None
    best_score = float("inf")

    for generation in range(1, max_generations + 1):

        population.sort(key=count_conflicts)
        current_best = population[0]
        current_score = count_conflicts(current_best)

        if current_score < best_score:
            best_score = current_score
            best_board = deepcopy(current_best)

        solved = is_valid_solution(current_best, puzzle)

        if on_event:
            on_event({
                "type": "generation",
                "generation": generation,
                "best_fitness": current_score,
                "best_board": deepcopy(current_best),
                "solved": solved,
            })

        if solved:
            return deepcopy(current_best)

        # Keep the best candidates
        next_population = [
            deepcopy(board) for board in population[:elite_count]
        ]

        # Generate the remaining population
        while len(next_population) < population_size:
            parent_a, parent_b = population[0], population[1]

            child = crossover(parent_a, parent_b, puzzle)

            if random.random() < mutation_rate:
                child = mutate(child, puzzle)

            next_population.append(child)

        population = next_population

    return None
