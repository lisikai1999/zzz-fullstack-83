from fastapi import APIRouter, Depends
from database import get_db
from models.wave import PathRequest, PathResult, PathWaypoint
from services.path_optimizer import optimize_path

router = APIRouter()


@router.post("/optimize", response_model=PathResult)
async def optimize(req: PathRequest, db=Depends(get_db)):
    wh = await db.execute_fetchall("SELECT num_aisles, aisle_length, cross_aisles FROM warehouse_config LIMIT 1")
    if not wh:
        return PathResult(path=[], total_distance=0, ordered_slots=[])
    warehouse_config = {"num_aisles": wh[0][0], "aisle_length": wh[0][1], "cross_aisles": wh[0][2]}

    placeholders = ",".join("?" * len(req.slot_ids))
    rows = await db.execute_fetchall(
        f"SELECT id, slot_code, aisle_index, position FROM slots WHERE id IN ({placeholders})",
        req.slot_ids,
    )
    slots_data = [{"id": r[0], "slot_code": r[1], "aisle_index": r[2], "position": r[3]} for r in rows]

    if not slots_data:
        return PathResult(path=[], total_distance=0, ordered_slots=[])

    result = optimize_path(slots_data, warehouse_config, strategy=req.strategy)
    return PathResult(
        path=[PathWaypoint(**wp) for wp in result["path"]],
        total_distance=result["total_distance"],
        ordered_slots=result["ordered_slots"],
    )


@router.post("/optimize-by-order")
async def optimize_by_order(order_id: int, strategy: str = "optimized", db=Depends(get_db)):
    wh = await db.execute_fetchall("SELECT num_aisles, aisle_length, cross_aisles FROM warehouse_config LIMIT 1")
    if not wh:
        return {"path": [], "total_distance": 0, "ordered_slots": []}
    warehouse_config = {"num_aisles": wh[0][0], "aisle_length": wh[0][1], "cross_aisles": wh[0][2]}

    rows = await db.execute_fetchall("""
        SELECT s.id, s.slot_code, s.aisle_index, s.position
        FROM order_lines ol
        JOIN slots s ON s.sku_id = ol.sku_id
        WHERE ol.order_id = ?
    """, (order_id,))
    slots_data = [{"id": r[0], "slot_code": r[1], "aisle_index": r[2], "position": r[3]} for r in rows]

    if not slots_data:
        return {"path": [], "total_distance": 0, "ordered_slots": []}

    return optimize_path(slots_data, warehouse_config, strategy=strategy)
