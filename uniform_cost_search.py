import heapq


def ucs(start, get_neighbors, is_goal, on_event=None):
    frontier = [(0, start)]
    while frontier:
        cost, board = heapq.heappop(frontier)  # cheapest first
        if on_event:
            on_event({"board": board})
        if is_goal(board):
            return board
        for neighbor in get_neighbors(board):
            heapq.heappush(frontier, (cost + 1, neighbor))
    return None
