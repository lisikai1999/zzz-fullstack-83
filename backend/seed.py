"""Generate demo warehouse data with realistic co-purchase patterns."""
import sqlite3
import random
from datetime import datetime, timedelta
from config import DB_PATH, WAREHOUSE_DEFAULTS
from database import init_db

random.seed(42)

NUM_SKUS = 50
NUM_ORDERS = 200
BUNDLE_GROUPS = [
    list(range(0, 5)),
    list(range(5, 10)),
    list(range(10, 14)),
    list(range(14, 18)),
    list(range(18, 22)),
    list(range(22, 25)),
]
BUNDLE_PROBABILITY = 0.6

CATEGORIES = ["电子", "食品", "日用", "服装", "文具", "家居", "美妆", "运动"]
AISLE_WIDTH = 3.0
SLOT_SPACING = 1.0
CROSS_AISLE_POSITIONS = [0, 10, 20]


def generate():
    init_db()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DELETE FROM slot_access_log")
    cur.execute("DELETE FROM wave_orders")
    cur.execute("DELETE FROM waves")
    cur.execute("DELETE FROM order_lines")
    cur.execute("DELETE FROM orders")
    cur.execute("DELETE FROM slots")
    cur.execute("DELETE FROM skus")
    cur.execute("DELETE FROM warehouse_config")

    num_aisles = WAREHOUSE_DEFAULTS["num_aisles"]
    aisle_length = WAREHOUSE_DEFAULTS["aisle_length"]

    cur.execute(
        "INSERT INTO warehouse_config (name, num_aisles, aisle_length, cross_aisles) VALUES (?,?,?,?)",
        (WAREHOUSE_DEFAULTS["name"], num_aisles, aisle_length, WAREHOUSE_DEFAULTS["cross_aisles"]),
    )

    skus = []
    for i in range(NUM_SKUS):
        code = f"SKU-{i+1:04d}"
        name = f"商品{i+1}"
        cat = CATEGORIES[i % len(CATEGORIES)]
        cur.execute("INSERT INTO skus (sku_code, name, category) VALUES (?,?,?)", (code, name, cat))
        skus.append(cur.lastrowid)

    slots = []
    sku_index = 0
    for aisle in range(num_aisles):
        for side in ["left", "right"]:
            for pos in range(aisle_length):
                code = f"A{aisle:02d}-{'L' if side == 'left' else 'R'}-{pos:02d}"
                x = aisle * AISLE_WIDTH + (0 if side == "left" else AISLE_WIDTH - 0.5)
                y = pos * SLOT_SPACING
                sku_id = skus[sku_index % NUM_SKUS] if sku_index < NUM_SKUS else None
                cur.execute(
                    "INSERT INTO slots (slot_code, aisle_index, side, position, x, y, sku_id) VALUES (?,?,?,?,?,?,?)",
                    (code, aisle, side, pos, x, y, sku_id),
                )
                slots.append(cur.lastrowid)
                sku_index += 1

    base_date = datetime(2024, 1, 1)
    for i in range(NUM_ORDERS):
        order_code = f"ORD-{i+1:05d}"
        created = base_date + timedelta(hours=random.randint(0, 24 * 180))
        cur.execute(
            "INSERT INTO orders (order_code, created_at, status) VALUES (?,?,?)",
            (order_code, created.isoformat(), "pending"),
        )
        order_id = cur.lastrowid

        order_skus = set()
        if random.random() < BUNDLE_PROBABILITY:
            group = random.choice(BUNDLE_GROUPS)
            for sid in group:
                if random.random() < 0.7:
                    order_skus.add(skus[sid])

        extra = random.randint(1, 4)
        for _ in range(extra):
            order_skus.add(random.choice(skus))

        for sku_id in order_skus:
            qty = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
            cur.execute(
                "INSERT INTO order_lines (order_id, sku_id, quantity) VALUES (?,?,?)",
                (order_id, sku_id, qty),
            )

    cur.execute("""
        SELECT ol.sku_id, s.id as slot_id
        FROM order_lines ol
        JOIN slots s ON s.sku_id = ol.sku_id
    """)
    access_rows = cur.fetchall()
    for sku_id, slot_id in access_rows:
        cur.execute("INSERT INTO slot_access_log (slot_id) VALUES (?)", (slot_id,))

    conn.commit()
    conn.close()
    print(f"Seeded: {num_aisles} aisles, {num_aisles * 2 * aisle_length} slots, {NUM_SKUS} SKUs, {NUM_ORDERS} orders")


if __name__ == "__main__":
    generate()
