import heapq

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def get_neighbors(state):
    i = state.index(0)
    r, c = divmod(i, 3)
    out = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            j = nr * 3 + nc
            s = list(state)
            s[i], s[j] = s[j], s[i]
            out.append(tuple(s))
    return out


def reconstruct_path(parent, state):
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


def ucs(start, on_event=None):
    frontier = [(0, start)]
    parent = {start: None}
    cost = {start: 0}
    visited = []

    while frontier:
        g, state = heapq.heappop(frontier)
        if g != cost[state]:
            continue
        if state == GOAL:
            return visited, reconstruct_path(parent, state)

        visited.append(state)
        if on_event:
            on_event({"board": [list(state[i:i + 3]) for i in range(0, 9, 3)]})

        for nxt in get_neighbors(state):
            ng = g + 1
            if ng < cost.get(nxt, float("inf")):
                cost[nxt] = ng
                parent[nxt] = state
                heapq.heappush(frontier, (ng, nxt))

    return visited, None


def solve(start, on_event=None):
    start = tuple(start)
    if sorted(start) != list(range(9)):
        return [], None
    return ucs(start, on_event)
