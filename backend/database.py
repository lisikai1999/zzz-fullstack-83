import sqlite3
import aiosqlite
from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS warehouse_config (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    num_aisles INTEGER NOT NULL,
    aisle_length INTEGER NOT NULL,
    cross_aisles INTEGER NOT NULL DEFAULT 3
);

CREATE TABLE IF NOT EXISTS skus (
    id INTEGER PRIMARY KEY,
    sku_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    category TEXT
);

CREATE TABLE IF NOT EXISTS slots (
    id INTEGER PRIMARY KEY,
    slot_code TEXT NOT NULL UNIQUE,
    aisle_index INTEGER NOT NULL,
    side TEXT NOT NULL CHECK(side IN ('left', 'right')),
    position INTEGER NOT NULL,
    x REAL NOT NULL,
    y REAL NOT NULL,
    sku_id INTEGER REFERENCES skus(id)
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY,
    order_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    status TEXT NOT NULL DEFAULT 'pending'
);

CREATE TABLE IF NOT EXISTS order_lines (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    sku_id INTEGER NOT NULL REFERENCES skus(id),
    quantity INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS waves (
    id INTEGER PRIMARY KEY,
    wave_code TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    total_orders INTEGER NOT NULL,
    total_skus INTEGER NOT NULL,
    estimated_distance REAL
);

CREATE TABLE IF NOT EXISTS wave_orders (
    id INTEGER PRIMARY KEY,
    wave_id INTEGER NOT NULL REFERENCES waves(id),
    order_id INTEGER NOT NULL REFERENCES orders(id)
);

CREATE TABLE IF NOT EXISTS slot_access_log (
    id INTEGER PRIMARY KEY,
    slot_id INTEGER NOT NULL REFERENCES slots(id),
    accessed_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_slots_aisle ON slots(aisle_index);
CREATE INDEX IF NOT EXISTS idx_order_lines_order ON order_lines(order_id);
CREATE INDEX IF NOT EXISTS idx_order_lines_sku ON order_lines(sku_id);
CREATE INDEX IF NOT EXISTS idx_slot_access_slot ON slot_access_log(slot_id);
"""


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    conn.close()


async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()
