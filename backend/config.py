import os

DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "warehouse.db"))

WAREHOUSE_DEFAULTS = {
    "name": "主仓库",
    "num_aisles": 10,
    "aisle_length": 20,
    "cross_aisles": 3,
}

WAVE_DEFAULTS = {
    "max_orders_per_wave": 5,
    "max_skus_per_wave": 20,
}
