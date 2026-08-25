from decimal import Decimal
from pydantic import BaseModel


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    qty: int
    price: Decimal

    model_config = {"from_attributes": True}


class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_price: Decimal
    status: str
    items: list[OrderItemResponse]

    model_config = {"from_attributes": True}
