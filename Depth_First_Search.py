#get_neighbors
# بتاخد الجيم الحالية اللي بنبعتها من الـ
# main
# وبتشتغل عليها عشان تطلع كل الجيمات الممكنة بعد حركة واحدة صحيحة.
# DFS بيستخدم الجيمات دي عشان يوصل للحل.

def DFS(start, get_neighbors):
    visited = set()
    frontier = [start]
    while frontier:
        grid = frontier.pop()
        if str(grid) in visited:
            continue
        visited.add(str(grid))
        if all(0 not in row for row in grid):
            return grid
        for neighbor in reversed(get_neighbors(grid)):
            frontier.append(neighbor)
    return None
