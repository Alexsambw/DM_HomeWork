import random
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order
import numpy as np

N = 10000
M = 50000
GROUP = 1000


def generate(p, q):
    random.seed(42)
    edges = set()
    while len(edges) < M:
        u = random.randrange(N)
        if p is None:
            v = random.randrange(N)
        else:
            group = u // GROUP
            if random.random() >= p:
                group = (group + random.randrange(1, N // GROUP)) % (N // GROUP)
            if random.random() < q:
                v = group * GROUP + random.randrange(10)
            else:
                v = group * GROUP + random.randrange(GROUP)
        if u != v:
            edges.add((u, v))
    return edges


def adjacency(edges):
    rows, cols = zip(*edges)
    graph = csr_matrix((np.ones(len(edges), dtype=int), (rows, cols)), shape=(N, N))
    return graph + graph.T  


def bfs(graph, start):
    order, parent = breadth_first_order(graph, start)
    order = order.tolist()
    parent = parent.tolist()
    dist = [-1] * N
    dist[start] = 0
    for v in order[1:]:
        dist[v] = dist[parent[v]] + 1
    return dist, order


def analyze(name, edges, removed=()):
    graph = adjacency(edges)
    vertices = [v for v in range(N) if v not in removed]
    seen = set()
    components = []
    diameter = 0
    pair = (vertices[0], vertices[0])
    good = 0
    for u in vertices:
        dist, order = bfs(graph, u)
        if u not in seen:
            seen.update(order)
            components.append(order)
        far = order[-1]
        if dist[far] > diameter:
            diameter = dist[far]
            pair = (u, far)
        if dist[far] <= 6:
            good += len(order) - 1
        else:
            good += sum(0 < d <= 6 for d in dist)

    sizes = [len(component) for component in components]
    n = len(vertices)
    total = n * (n - 1)
    internal = sum(u // GROUP == v // GROUP for u, v in edges)
    print(name, n, len(edges), round(internal / len(edges) * 100, 2), len(sizes), sorted(sizes, reverse=True), round(max(sizes) / n * 100, 4), diameter, pair, good, total, round(good / total * 100, 6), 'да' if good == total else 'нет', sep=' | ', flush=True)


if __name__ == '__main__':
    print('Модель | Вершины | Рёбра | Внутри групп, % | Компоненты | Размеры | Крупнейшая, % | Диаметр | Пара | Пар <= 6 | Всего пар | Доля, % | Обещание', flush=True) # ИИ помог
    edges = generate(0.8, 0.2)
    analyze('Исходная', edges)

    degrees = [0] * N
    for u, v in edges:
        degrees[u] += 1
        degrees[v] += 1
    removed = set(sorted(range(N), key=lambda v: degrees[v], reverse=True)[:100])
    remaining = {(u, v) for u, v in edges if u not in removed and v not in removed}
    analyze('Без 100 хабов', remaining, removed)

    analyze('p = 0.5', generate(0.5, 0.2))
    analyze('q = 0', generate(0.8, 0))
    analyze('Случайная', generate(None, 0))
