from fastapi import APIRouter, Depends
from database import get_db
from models.wave import WavePlanRequest, Wave, WaveOrder
from services.wave_planner import plan_waves
from services.path_optimizer import optimize_path

router = APIRouter()


@router.post("/plan")
async def create_wave_plan(req: WavePlanRequest, db=Depends(get_db)):
    placeholders = ",".join("?" * len(req.order_ids))
    rows = await db.execute_fetchall(
        f"SELECT id, order_code FROM orders WHERE id IN ({placeholders})", req.order_ids
    )
    order_map = {r[0]: r[1] for r in rows}

    orders_with_skus = []
    for order_id in req.order_ids:
        if order_id not in order_map:
            continue
        lines = await db.execute_fetchall(
            "SELECT sku_id FROM order_lines WHERE order_id = ?", (order_id,)
        )
        sku_ids = {l[0] for l in lines}
        orders_with_skus.append({
            "order_id": order_id,
            "order_code": order_map[order_id],
            "sku_ids": sku_ids,
        })

    if not orders_with_skus:
        return []

    waves = plan_waves(orders_with_skus, req.max_orders_per_wave, req.max_skus_per_wave)

    wh = await db.execute_fetchall("SELECT num_aisles, aisle_length, cross_aisles FROM warehouse_config LIMIT 1")
    warehouse_config = {"num_aisles": wh[0][0], "aisle_length": wh[0][1], "cross_aisles": wh[0][2]} if wh else None

    result = []
    for i, w in enumerate(waves):
        wave_code = f"WAVE-{i+1:03d}"

        estimated_distance = None
        if warehouse_config:
            sku_ids_list = list(w["sku_set"])
            if sku_ids_list:
                placeholders_sku = ",".join("?" * len(sku_ids_list))
                slot_rows = await db.execute_fetchall(
                    f"SELECT id, slot_code, aisle_index, position FROM slots WHERE sku_id IN ({placeholders_sku})",
                    sku_ids_list,
                )
                slots_data = [{"id": r[0], "slot_code": r[1], "aisle_index": r[2], "position": r[3]} for r in slot_rows]
                if slots_data:
                    path_result = optimize_path(slots_data, warehouse_config)
                    estimated_distance = path_result["total_distance"]

        await db.execute(
            "INSERT OR REPLACE INTO waves (wave_code, total_orders, total_skus, estimated_distance) VALUES (?,?,?,?)",
            (wave_code, w["total_orders"], w["total_skus"], estimated_distance),
        )
        await db.commit()
        wave_row = await db.execute_fetchall(
            "SELECT id FROM waves WHERE wave_code = ?", (wave_code,)
        )
        wave_id = wave_row[0][0]

        for oid in w["order_ids"]:
            await db.execute(
                "INSERT INTO wave_orders (wave_id, order_id) VALUES (?,?)", (wave_id, oid)
            )
        await db.commit()

        result.append({
            "id": wave_id,
            "wave_code": wave_code,
            "total_orders": w["total_orders"],
            "total_skus": w["total_skus"],
            "estimated_distance": estimated_distance,
            "order_ids": w["order_ids"],
            "order_codes": w["order_codes"],
            "sku_ids": list(w["sku_set"]),
        })

    return result


@router.get("")
async def list_waves(db=Depends(get_db)):
    rows = await db.execute_fetchall(
        "SELECT id, wave_code, created_at, total_orders, total_skus, estimated_distance FROM waves ORDER BY id DESC"
    )
    result = []
    for r in rows:
        orders = await db.execute_fetchall(
            "SELECT o.id, o.order_code FROM wave_orders wo JOIN orders o ON wo.order_id = o.id WHERE wo.wave_id = ?",
            (r[0],),
        )
        result.append({
            "id": r[0], "wave_code": r[1], "created_at": r[2],
            "total_orders": r[3], "total_skus": r[4], "estimated_distance": r[5],
            "orders": [{"order_id": o[0], "order_code": o[1]} for o in orders],
        })
    return result


@router.get("/{wave_id}")
async def get_wave(wave_id: int, db=Depends(get_db)):
    row = await db.execute_fetchall("SELECT * FROM waves WHERE id = ?", (wave_id,))
    if not row:
        return {"error": "not found"}
    orders = await db.execute_fetchall(
        "SELECT o.id, o.order_code FROM wave_orders wo JOIN orders o ON wo.order_id = o.id WHERE wo.wave_id = ?",
        (wave_id,),
    )
    sku_rows = await db.execute_fetchall("""
        SELECT DISTINCT ol.sku_id, sk.sku_code, s.id as slot_id, s.slot_code
        FROM wave_orders wo
        JOIN order_lines ol ON ol.order_id = wo.order_id
        JOIN skus sk ON ol.sku_id = sk.id
        LEFT JOIN slots s ON s.sku_id = ol.sku_id
        WHERE wo.wave_id = ?
    """, (wave_id,))
    return {
        "id": row[0][0], "wave_code": row[0][1],
        "total_orders": row[0][3], "total_skus": row[0][4],
        "orders": [{"order_id": o[0], "order_code": o[1]} for o in orders],
        "skus": [{"sku_id": s[0], "sku_code": s[1], "slot_id": s[2], "slot_code": s[3]} for s in sku_rows],
    }
