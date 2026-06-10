from pydantic import BaseModel
from typing import Optional


class WarehouseConfig(BaseModel):
    id: Optional[int] = None
    name: str
    num_aisles: int
    aisle_length: int
    cross_aisles: int = 3


class Slot(BaseModel):
    id: Optional[int] = None
    slot_code: str
    aisle_index: int
    side: str
    position: int
    x: float
    y: float
    sku_id: Optional[int] = None
    sku_code: Optional[str] = None
    sku_name: Optional[str] = None


class HeatmapItem(BaseModel):
    slot_id: int
    slot_code: str
    x: float
    y: float
    count: int
