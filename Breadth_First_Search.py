from collections import deque
def bfs(start, get_neighbors, is_goal, on_event=None):
    visited = []
    queue = deque([[start]])

    while queue:
        path = queue.popleft()  # أول عنصر (FIFO)
        state = path[-1]

        if state in visited:
            continue
        visited.append(state)
        if on_event is not None:
            on_event({"board": [row[:] for row in state]})

        if is_goal(state):
            return path, visited

        for neighbor in get_neighbors(state):
            if neighbor not in visited:
                queue.append(path + [neighbor])
    return None, visited  # مفيش حل
