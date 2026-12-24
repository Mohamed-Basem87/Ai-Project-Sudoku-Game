#get_neighbors
# بتاخد الجيم الحالية اللي بنبعتها من الـ
# main
# وبتشتغل عليها عشان تطلع كل الجيمات الممكنة بعد حركة واحدة صحيحة.
# DFS بيستخدم الجيمات دي عشان يوصل للحل.
def DFS(start, get_neighbors, on_event=None):
    visited = set()
    frontier = [start]
    while frontier:
        grid = frontier.pop()
        key = tuple(tuple(row) for row in grid)
        if key in visited: continue
        visited.add(key)
        if on_event:
            on_event({"type": "visit","board": grid})
        if all(0 not in row for row in grid): return grid
        for neighbor in reversed(get_neighbors(grid)):
            frontier.append(neighbor)
    return None
