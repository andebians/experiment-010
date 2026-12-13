from collections import Counter, deque


def signature(parent):
    # Strip incoming trees, then record each directed cycle up to rotation.
    indeg = Counter(parent)
    children = [[] for _ in parent]
    queue = deque(i for i in range(len(parent)) if not indeg[i])
    while queue:
        x = queue.popleft()
        y = parent[x]
        children[y].append(tuple(sorted(children[x])))
        indeg[y] -= 1
        if not indeg[y]:
            queue.append(y)
    components = []
    for x in range(len(parent)):
        cycle = []
        while indeg[x]:
            indeg[x] = 0
            cycle.append(tuple(sorted(children[x])))
            x = parent[x]
        if cycle:
            components.append(min(tuple(cycle[i:]+cycle[:i]) for i in range(len(cycle))))
    return sorted(components)
