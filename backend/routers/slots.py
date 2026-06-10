from fastapi import APIRouter, Depends
from database import get_db
from models.wave import SlotOptimizeRequest, CooccurrenceItem, SlotSuggestion
from services.slot_optimizer import compute_cooccurrence, suggest_relocations

router = APIRouter()


@router.get("/cooccurrence")
async def get_cooccurrence(min_support: int = 3, limit: int = 50, db=Depends(get_db)):
    rows = await db.execute_fetchall("SELECT order_id, sku_id FROM order_lines")
    order_lines_by_order = {}
    for r in rows:
        order_lines_by_order.setdefault(r[0], []).append(r[1])

    total_orders = len(order_lines_by_order)
    pairs = compute_cooccurrence(order_lines_by_order, total_orders, min_support)

    sku_rows = await db.execute_fetchall("SELECT id, sku_code FROM skus")
    sku_map = {r[0]: r[1] for r in sku_rows}

    wh = await db.execute_fetchall("SELECT num_aisles, aisle_length, cross_aisles FROM warehouse_config LIMIT 1")
    warehouse_config = {"num_aisles": wh[0][0], "aisle_length": wh[0][1], "cross_aisles": wh[0][2]} if wh else None

    slot_rows = await db.execute_fetchall("SELECT sku_id, id, slot_code, aisle_index, position FROM slots WHERE sku_id IS NOT NULL")
    slot_assign = {r[0]: {"slot_id": r[1], "slot_code": r[2], "aisle_index": r[3], "position": r[4]} for r in slot_rows}

    result = []
    from services.graph_builder import build_graph, slot_to_node, dijkstra
    graph = None
    if warehouse_config:
        graph, _ = build_graph(warehouse_config["num_aisles"], warehouse_config["aisle_length"], warehouse_config["cross_aisles"])

    for a, b, count, lift in pairs[:limit]:
        current_dist = 0
        if graph and a in slot_assign and b in slot_assign:
            na = slot_to_node(slot_assign[a]["aisle_index"], slot_assign[a]["position"])
            nb = slot_to_node(slot_assign[b]["aisle_index"], slot_assign[b]["position"])
            dist, _ = dijkstra(graph, na, nb)
            current_dist = round(dist.get(nb, 0), 2)

        result.append({
            "sku_a_id": a, "sku_a_code": sku_map.get(a, ""),
            "sku_b_id": b, "sku_b_code": sku_map.get(b, ""),
            "count": count, "lift": lift, "current_distance": current_dist,
        })

    return result


@router.post("/optimize")
async def optimize_slots(req: SlotOptimizeRequest, db=Depends(get_db)):
    rows = await db.execute_fetchall("SELECT order_id, sku_id FROM order_lines")
    order_lines_by_order = {}
    for r in rows:
        order_lines_by_order.setdefault(r[0], []).append(r[1])

    total_orders = len(order_lines_by_order)
    pairs = compute_cooccurrence(order_lines_by_order, total_orders, req.min_support)

    wh = await db.execute_fetchall("SELECT num_aisles, aisle_length, cross_aisles FROM warehouse_config LIMIT 1")
    if not wh:
        return []
    warehouse_config = {"num_aisles": wh[0][0], "aisle_length": wh[0][1], "cross_aisles": wh[0][2]}

    slot_rows = await db.execute_fetchall("""
        SELECT s.sku_id, s.id, s.slot_code, s.aisle_index, s.position, s.side, s.x, s.y
        FROM slots s WHERE s.sku_id IS NOT NULL
    """)
    slot_assignments = {r[0]: {"slot_id": r[1], "slot_code": r[2], "aisle_index": r[3], "position": r[4], "side": r[5], "x": r[6], "y": r[7], "sku_id": r[0]} for r in slot_rows}

    all_slots = await db.execute_fetchall("SELECT id, slot_code, aisle_index, position, sku_id, side, x, y FROM slots")
    all_slots_list = [{"slot_id": r[0], "slot_code": r[1], "aisle_index": r[2], "position": r[3], "sku_id": r[4], "side": r[5], "x": r[6], "y": r[7]} for r in all_slots]

    suggestions = suggest_relocations(pairs, slot_assignments, warehouse_config, all_slots_list, req.max_suggestions)

    sku_rows = await db.execute_fetchall("SELECT id, sku_code, name FROM skus")
    sku_info = {r[0]: {"sku_code": r[1], "name": r[2]} for r in sku_rows}

    result = []
    for s in suggestions:
        sku = sku_info.get(s["sku_id"], {})
        from_slot = s["from_slot"]
        to_slot = s["to_slot"]
        result.append({
            "sku_id": s["sku_id"],
            "sku_code": sku.get("sku_code", ""),
            "sku_name": sku.get("name", ""),
            "from_slot_id": from_slot["slot_id"],
            "from_slot_code": from_slot["slot_code"],
            "from_x": from_slot["x"],
            "from_y": from_slot["y"],
            "to_slot_id": to_slot["slot_id"] if to_slot else None,
            "to_slot_code": to_slot["slot_code"] if to_slot else None,
            "to_x": to_slot["x"] if to_slot else None,
            "to_y": to_slot["y"] if to_slot else None,
            "reason": f"与常共购商品距离过远 (当前距离: {s['current_distance']}, 共现次数: {s['count']})",
            "distance_saved": s["distance_saved"],
        })

    return result
