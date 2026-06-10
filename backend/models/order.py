from pydantic import BaseModel
from typing import Optional, List


class SKU(BaseModel):
    id: Optional[int] = None
    sku_code: str
    name: str
    category: Optional[str] = None


class OrderLine(BaseModel):
    id: Optional[int] = None
    order_id: int
    sku_id: int
    quantity: int = 1
    sku_code: Optional[str] = None
    slot_code: Optional[str] = None


class Order(BaseModel):
    id: Optional[int] = None
    order_code: str
    created_at: Optional[str] = None
    status: str = "pending"
    lines: List[OrderLine] = []
