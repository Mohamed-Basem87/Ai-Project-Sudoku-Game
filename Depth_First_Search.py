graph={
     "S":["A","B","D"],
     "A":["C"],
     "B":["D"],
     "C":["D","G"],
     "D":["G"]

}

def DFS(graph,start,goal):
    visited=[]
    frointer=[[start]]
    while frointer:
        path=frointer.pop()
        node=path[-1]
        if node in visited:
            continue
        visited.append(node)
        if node ==goal:
            return path
        else:
            adjacent_nodes=graph.get(node,[])
            for node2 in reversed(adjacent_nodes):
                new_path=path.copy()
                new_path.append(node2)
                frointer.append(new_path)


solution=DFS(graph,"S","G")
print("Solution is : ",solution)