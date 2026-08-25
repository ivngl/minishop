from pydantic import BaseModel, Field


class CartItemRequest(BaseModel):
    product_id: int
    qty: int = Field(gt=0)


class CartItemResponse(BaseModel):
    id: int
    product_id: int
    qty: int

    model_config = {"from_attributes": True}


class CartResponse(BaseModel):
    id: int
    user_id: int
    items: list[CartItemResponse]

    model_config = {"from_attributes": True}
