import heapq
GOAL = (1, 2, 3,
        4, 5, 6,
        7, 8, 0)

def get_neighbors(state):
    neighbors = []

    i = state.index(0)
    row, col = divmod(i, 3)

    moves = {
        "Up": (-1, 0),
        "Down": (1, 0),
        "Left": (0, -1),
        "Right": (0, 1)
    }

    for dr, dc in moves.values():
        r, c = row + dr, col + dc

        if 0 <= r < 3 and 0 <= c < 3:
            j = r * 3 + c

            new_state = list(state)
            new_state[i], new_state[j] = new_state[j], new_state[i]

            neighbors.append(tuple(new_state))

    return neighbors

def reconstruct_path(parent, state):
    path = []

    while state is not None:
        path.append(state)
        state = parent[state]

    return path[::-1]


def is_solvable(state):
    a = [x for x in state if x != 0]
    inv = sum(a[i] > a[j]
              for i in range(len(a))
              for j in range(i + 1, len(a)))
    return inv % 2 == 0

def ucs(start):
    frontier = [(0, start)]

    parent = {start: None}
    cost = {start: 0}

    visited_order = []

    while frontier:
        g, state = heapq.heappop(frontier)

        if g != cost[state]:
            continue

        if state == GOAL:
            return visited_order, reconstruct_path(parent, state)

        visited_order.append(state)

        for nxt in get_neighbors(state):
            new_g = g + 1

            if nxt not in cost or new_g < cost[nxt]:
                cost[nxt] = new_g
                parent[nxt] = state

                heapq.heappush(frontier, (new_g, nxt))

    return visited_order, None

def solve(start):
    start = tuple(start)

    if sorted(start) != list(range(9)) or not is_solvable(start):
        return [], None

    return ucs(start)
def show(state):
    for i in range(0, 9, 3):
        print(*(x if x else "_" for x in state[i:i+3]))
    print()
