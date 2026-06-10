from pydantic import BaseModel
from typing import Optional, List


class WaveOrder(BaseModel):
    order_id: int
    order_code: str


class Wave(BaseModel):
    id: Optional[int] = None
    wave_code: str
    created_at: Optional[str] = None
    total_orders: int
    total_skus: int
    estimated_distance: Optional[float] = None
    orders: List[WaveOrder] = []


class WavePlanRequest(BaseModel):
    order_ids: List[int]
    max_orders_per_wave: int = 5
    max_skus_per_wave: int = 20


class PathRequest(BaseModel):
    slot_ids: List[int]
    strategy: str = "optimized"


class PathWaypoint(BaseModel):
    x: float
    y: float
    type: str
    slot_id: Optional[int] = None
    slot_code: Optional[str] = None


class PathResult(BaseModel):
    path: List[PathWaypoint]
    total_distance: float
    ordered_slots: List[int]


class SlotOptimizeRequest(BaseModel):
    min_support: int = 3
    max_suggestions: int = 20


class SlotSuggestion(BaseModel):
    sku_id: int
    sku_code: str
    sku_name: str
    from_slot_id: int
    from_slot_code: str
    to_slot_id: int
    to_slot_code: str
    reason: str
    distance_saved: float


class CooccurrenceItem(BaseModel):
    sku_a_id: int
    sku_a_code: str
    sku_b_id: int
    sku_b_code: str
    count: int
    lift: float
    current_distance: float
