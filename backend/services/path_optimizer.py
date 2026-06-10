"""Picking path optimization using Dijkstra + nearest-neighbor + 2-opt."""
from services.graph_builder import (
    build_graph, slot_to_node, get_entry_node, node_to_xy,
    compute_distance_matrix, dijkstra, reconstruct_path,
)


def optimize_path(slots_data, warehouse_config, strategy="optimized"):
    """
    Calculate optimal picking path for given slots.

    slots_data: list of dicts with aisle_index, position, id, slot_code
    strategy: "optimized" (NN+2-opt) or "serpentine" (S-shape)
    """
    num_aisles = warehouse_config["num_aisles"]
    aisle_length = warehouse_config["aisle_length"]
    cross_aisles = warehouse_config.get("cross_aisles", 3)

    graph, cross_positions = build_graph(num_aisles, aisle_length, cross_aisles)
    entry = get_entry_node(cross_positions)

    pick_nodes = []
    node_slot_map = {}
    for s in slots_data:
        node = slot_to_node(s["aisle_index"], s["position"])
        pick_nodes.append(node)
        node_slot_map[node] = s

    all_nodes = [entry] + pick_nodes
    dist_matrix, path_segments = compute_distance_matrix(graph, all_nodes)

    if strategy == "serpentine":
        order = _serpentine_order(slots_data)
    else:
        order = _nn_2opt(dist_matrix, len(all_nodes))

    waypoints = []
    total_distance = 0.0
    ordered_slots = []

    waypoints.append({
        "x": node_to_xy(entry)[0],
        "y": node_to_xy(entry)[1],
        "type": "start",
        "slot_id": None,
        "slot_code": None,
    })

    for idx in range(len(order) - 1):
        i, j = order[idx], order[idx + 1]
        total_distance += dist_matrix[i][j]
        segment = path_segments[i][j]
        for node in segment[1:]:
            x, y = node_to_xy(node)
            wp_type = "pick" if node in node_slot_map else "waypoint"
            wp = {"x": x, "y": y, "type": wp_type, "slot_id": None, "slot_code": None}
            if wp_type == "pick":
                wp["slot_id"] = node_slot_map[node]["id"]
                wp["slot_code"] = node_slot_map[node]["slot_code"]
                ordered_slots.append(node_slot_map[node]["id"])
            waypoints.append(wp)

    return {
        "path": waypoints,
        "total_distance": round(total_distance, 2),
        "ordered_slots": ordered_slots,
    }


def _nn_2opt(dist_matrix, n):
    """Nearest-neighbor heuristic followed by 2-opt improvement."""
    visited = [False] * n
    tour = [0]
    visited[0] = True

    for _ in range(n - 1):
        last = tour[-1]
        best_next = -1
        best_dist = float("inf")
        for j in range(n):
            if not visited[j] and dist_matrix[last][j] < best_dist:
                best_dist = dist_matrix[last][j]
                best_next = j
        if best_next == -1:
            break
        tour.append(best_next)
        visited[best_next] = True

    improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 1):
            for j in range(i + 1, len(tour)):
                # For open-path TSP (no return to start):
                # Reversing segment tour[i:j+1] removes edges (i-1,i) and (j,j+1)
                # and adds edges (i-1,j) and (i,j+1)
                # At the end of the tour (j == len-1), there's no (j,j+1) edge.
                if j < len(tour) - 1:
                    d_before = dist_matrix[tour[i - 1]][tour[i]] + dist_matrix[tour[j]][tour[j + 1]]
                    d_after = dist_matrix[tour[i - 1]][tour[j]] + dist_matrix[tour[i]][tour[j + 1]]
                else:
                    # Only one edge changes: (i-1, i) becomes (i-1, j)
                    d_before = dist_matrix[tour[i - 1]][tour[i]]
                    d_after = dist_matrix[tour[i - 1]][tour[j]]

                if d_after < d_before:
                    tour[i:j + 1] = tour[i:j + 1][::-1]
                    improved = True

    return tour


def _serpentine_order(slots_data):
    """S-shape traversal: sort by aisle then alternate direction."""
    by_aisle = {}
    for i, s in enumerate(slots_data):
        by_aisle.setdefault(s["aisle_index"], []).append((i, s["position"]))

    order = [0]
    direction_down = True
    for aisle in sorted(by_aisle.keys()):
        positions = by_aisle[aisle]
        positions.sort(key=lambda x: x[1], reverse=not direction_down)
        for idx, _ in positions:
            order.append(idx + 1)
        direction_down = not direction_down

    return order
