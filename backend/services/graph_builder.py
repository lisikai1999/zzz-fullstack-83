"""Build a graph representation of warehouse walkable paths."""
import heapq
from config import WAREHOUSE_DEFAULTS

AISLE_WIDTH = 3.0
SLOT_SPACING = 1.0


def build_graph(num_aisles, aisle_length, cross_aisles=3):
    """
    Build adjacency-list graph of walkable warehouse positions.

    Nodes: (type, index, position)
      - ("aisle", aisle_idx, y_pos): point in picking aisle
      - ("cross", cross_idx, x_pos): point in cross-aisle

    Cross-aisles at y=0, y=mid, y=max connect all picking aisles.
    """
    graph = {}
    cross_positions = []
    if cross_aisles >= 2:
        step = (aisle_length - 1) / (cross_aisles - 1)
        cross_positions = [int(round(i * step)) for i in range(cross_aisles)]
    else:
        cross_positions = [0, aisle_length - 1]

    for a in range(num_aisles):
        for y in range(aisle_length):
            node = ("aisle", a, y)
            graph[node] = []
            if y > 0:
                prev = ("aisle", a, y - 1)
                graph[node].append((prev, SLOT_SPACING))
                graph.setdefault(prev, []).append((node, SLOT_SPACING))

    for ci, cy in enumerate(cross_positions):
        for a in range(num_aisles):
            cross_node = ("cross", ci, a)
            graph[cross_node] = []
            aisle_node = ("aisle", a, cy)
            graph[cross_node].append((aisle_node, 0.5))
            graph[aisle_node].append((cross_node, 0.5))
            if a > 0:
                prev_cross = ("cross", ci, a - 1)
                dist = AISLE_WIDTH
                graph[cross_node].append((prev_cross, dist))
                graph[prev_cross].append((cross_node, dist))

    return graph, cross_positions


def slot_to_node(aisle_index, position):
    return ("aisle", aisle_index, position)


def get_entry_node(cross_positions):
    return ("cross", 0, 0)


def node_to_xy(node):
    if node[0] == "aisle":
        _, aisle_idx, y_pos = node
        x = aisle_idx * AISLE_WIDTH + AISLE_WIDTH / 2
        y = y_pos * SLOT_SPACING
    else:
        _, cross_idx, x_pos = node
        x = x_pos * AISLE_WIDTH + AISLE_WIDTH / 2
        y = 0
    return x, y


def dijkstra(graph, start, end=None):
    dist = {start: 0}
    prev = {start: None}
    heap = [(0, id(start), start)]
    visited = set()

    while heap:
        d, _, u = heapq.heappop(heap)
        if u in visited:
            continue
        visited.add(u)
        if u == end:
            break
        for v, w in graph.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, id(v), v))

    return dist, prev


def reconstruct_path(prev, start, end):
    path = []
    node = end
    while node is not None:
        path.append(node)
        node = prev.get(node)
    path.reverse()
    if path and path[0] == start:
        return path
    return []


def compute_distance_matrix(graph, nodes):
    n = len(nodes)
    matrix = [[0.0] * n for _ in range(n)]
    paths = [[[] for _ in range(n)] for _ in range(n)]

    for i, src in enumerate(nodes):
        dist, prev = dijkstra(graph, src)
        for j, dst in enumerate(nodes):
            if i != j:
                matrix[i][j] = dist.get(dst, float("inf"))
                paths[i][j] = reconstruct_path(prev, src, dst)

    return matrix, paths
