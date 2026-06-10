"""Slot optimization: co-occurrence analysis and relocation suggestions."""
from collections import defaultdict
from services.graph_builder import build_graph, slot_to_node, compute_distance_matrix


def compute_cooccurrence(order_lines_by_order, total_orders, min_support=3):
    """
    Build co-occurrence matrix from order history.

    order_lines_by_order: dict {order_id: [sku_id, ...]}
    Returns: list of (sku_a, sku_b, count, lift) sorted by lift desc
    """
    pair_count = defaultdict(int)
    sku_count = defaultdict(int)

    for order_id, sku_ids in order_lines_by_order.items():
        unique_skus = list(set(sku_ids))
        for sku in unique_skus:
            sku_count[sku] += 1
        for i in range(len(unique_skus)):
            for j in range(i + 1, len(unique_skus)):
                a, b = min(unique_skus[i], unique_skus[j]), max(unique_skus[i], unique_skus[j])
                pair_count[(a, b)] += 1

    results = []
    for (a, b), count in pair_count.items():
        if count < min_support:
            continue
        p_a = sku_count[a] / total_orders
        p_b = sku_count[b] / total_orders
        p_ab = count / total_orders
        lift = p_ab / (p_a * p_b) if (p_a * p_b) > 0 else 0
        results.append((a, b, count, round(lift, 2)))

    results.sort(key=lambda x: x[3], reverse=True)
    return results


def suggest_relocations(cooccurrence_pairs, slot_assignments, warehouse_config, all_slots, max_suggestions=20):
    """
    Generate relocation suggestions for frequently co-purchased SKUs that are far apart.

    slot_assignments: dict {sku_id: {"slot_id", "slot_code", "aisle_index", "position"}}
    all_slots: list of ALL slot dicts (including empty ones) with keys: slot_id, slot_code, aisle_index, position, sku_id
    """
    num_aisles = warehouse_config["num_aisles"]
    aisle_length = warehouse_config["aisle_length"]
    cross_aisles = warehouse_config.get("cross_aisles", 3)
    graph, _ = build_graph(num_aisles, aisle_length, cross_aisles)

    all_slots_by_pos = {}
    for s in all_slots:
        key = (s["aisle_index"], s["position"], s.get("side", "left"))
        all_slots_by_pos.setdefault((s["aisle_index"], s["position"]), []).append(s)

    suggestions = []
    occupied_slots = {v["slot_id"] for v in slot_assignments.values()}

    for sku_a, sku_b, count, lift in cooccurrence_pairs:
        if sku_a not in slot_assignments or sku_b not in slot_assignments:
            continue

        sa = slot_assignments[sku_a]
        sb = slot_assignments[sku_b]

        node_a = slot_to_node(sa["aisle_index"], sa["position"])
        node_b = slot_to_node(sb["aisle_index"], sb["position"])

        from services.graph_builder import dijkstra
        dist, _ = dijkstra(graph, node_a, node_b)
        current_dist = dist.get(node_b, float("inf"))

        if current_dist <= 3.0:
            continue

        target = _find_adjacent_slot(sa, occupied_slots, aisle_length, num_aisles, all_slots_by_pos)
        if not target:
            continue

        node_target = slot_to_node(target["aisle_index"], target["position"])
        dist2, _ = dijkstra(graph, node_a, node_target)
        new_dist = dist2.get(node_target, float("inf"))
        saved = current_dist - new_dist

        if saved > 0:
            suggestions.append({
                "sku_id": sku_b,
                "from_slot": sb,
                "to_slot": target,
                "count": count,
                "lift": lift,
                "distance_saved": round(saved, 2),
                "current_distance": round(current_dist, 2),
                "paired_with_sku": sku_a,
            })
            occupied_slots.add(target["slot_id"])

        if len(suggestions) >= max_suggestions:
            break

    suggestions.sort(key=lambda x: x["count"] * x["distance_saved"], reverse=True)
    return suggestions[:max_suggestions]


def _find_adjacent_slot(anchor, occupied, aisle_length, num_aisles, all_slots_by_pos):
    """Find an empty slot adjacent to anchor, preferring same side of the aisle."""
    aisle = anchor["aisle_index"]
    pos = anchor["position"]
    side = anchor.get("side", "left")

    candidates = []
    # Same aisle, nearby positions
    for dp in [1, -1, 2, -2, 3, -3]:
        np = pos + dp
        if 0 <= np < aisle_length:
            candidates.append((aisle, np))
    # Adjacent aisles
    for da in [1, -1]:
        na = aisle + da
        if 0 <= na < num_aisles:
            for dp in [0, 1, -1]:
                np = pos + dp
                if 0 <= np < aisle_length:
                    candidates.append((na, np))

    # First pass: match same side
    for a, p in candidates:
        slot_list = all_slots_by_pos.get((a, p), [])
        for slot in slot_list:
            if slot["slot_id"] not in occupied and slot.get("sku_id") is None and slot.get("side") == side:
                return slot

    # Second pass: accept opposite side only within same aisle
    for a, p in candidates:
        if a != aisle:
            continue
        slot_list = all_slots_by_pos.get((a, p), [])
        for slot in slot_list:
            if slot["slot_id"] not in occupied and slot.get("sku_id") is None:
                return slot

    return None
