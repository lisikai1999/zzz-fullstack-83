from fastapi import APIRouter, Depends
from database import get_db
from models.warehouse import WarehouseConfig, Slot, HeatmapItem
from seed import generate

router = APIRouter()


@router.get("", response_model=WarehouseConfig)
async def get_warehouse(db=Depends(get_db)):
    row = await db.execute_fetchall("SELECT * FROM warehouse_config LIMIT 1")
    if not row:
        return WarehouseConfig(name="未配置", num_aisles=0, aisle_length=0, cross_aisles=3)
    r = row[0]
    return WarehouseConfig(id=r[0], name=r[1], num_aisles=r[2], aisle_length=r[3], cross_aisles=r[4])


@router.get("/slots", response_model=list[Slot])
async def get_slots(db=Depends(get_db)):
    rows = await db.execute_fetchall("""
        SELECT s.id, s.slot_code, s.aisle_index, s.side, s.position, s.x, s.y,
               s.sku_id, sk.sku_code, sk.name
        FROM slots s LEFT JOIN skus sk ON s.sku_id = sk.id
        ORDER BY s.aisle_index, s.position
    """)
    return [Slot(id=r[0], slot_code=r[1], aisle_index=r[2], side=r[3], position=r[4],
                 x=r[5], y=r[6], sku_id=r[7], sku_code=r[8], sku_name=r[9]) for r in rows]


@router.get("/heatmap", response_model=list[HeatmapItem])
async def get_heatmap(db=Depends(get_db)):
    rows = await db.execute_fetchall("""
        SELECT s.id, s.slot_code, s.x, s.y, COUNT(sal.id) as cnt
        FROM slots s LEFT JOIN slot_access_log sal ON sal.slot_id = s.id
        GROUP BY s.id
        ORDER BY cnt DESC
    """)
    return [HeatmapItem(slot_id=r[0], slot_code=r[1], x=r[2], y=r[3], count=r[4]) for r in rows]


@router.get("/orders")
async def get_orders(db=Depends(get_db), limit: int = 50, offset: int = 0):
    rows = await db.execute_fetchall(
        "SELECT id, order_code, created_at, status FROM orders ORDER BY id DESC LIMIT ? OFFSET ?",
        (limit, offset),
    )
    orders = []
    for r in rows:
        lines = await db.execute_fetchall("""
            SELECT ol.id, ol.sku_id, ol.quantity, sk.sku_code, s.slot_code
            FROM order_lines ol
            JOIN skus sk ON ol.sku_id = sk.id
            LEFT JOIN slots s ON s.sku_id = ol.sku_id
            WHERE ol.order_id = ?
        """, (r[0],))
        orders.append({
            "id": r[0], "order_code": r[1], "created_at": r[2], "status": r[3],
            "lines": [{"sku_id": l[1], "quantity": l[2], "sku_code": l[3], "slot_code": l[4]} for l in lines]
        })
    return orders


@router.post("/seed")
async def seed_data():
    generate()
    return {"status": "ok", "message": "Demo data generated"}
