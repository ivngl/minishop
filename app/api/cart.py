from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from sqlalchemy import select
from app.api.dependencies import current_user_id
from app.db.engine import get_db
from app.exceptions import NotFoundError
from app.models.cart import Cart
from app.schemas.cart import CartResponse, CartItemRequest
from app.services import cart

router = APIRouter(prefix="/cart", tags=["cart"])


async def _cart_response(session, user_id):
    result = await session.execute(
        select(Cart).options(selectinload(Cart.items)).where(Cart.user_id == user_id)
    )
    return result.scalar_one_or_none()


@router.get("", response_model=CartResponse)
async def get_cart(user_id: int = Depends(current_user_id), session: AsyncSession = Depends(get_db)):
    result = await cart.get_or_create_cart(session, user_id)
    return result


@router.post("/items", response_model=CartResponse)
async def add_item(
    data: CartItemRequest,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await cart.add_item(session, user_id, data.product_id, data.qty)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.patch("/items/{product_id}", response_model=CartResponse)
async def update_item(
    product_id: int,
    data: CartItemRequest,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await cart.update_item(session, user_id, product_id, data.qty)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.delete("/items/{product_id}", status_code=204)
async def remove_item(
    product_id: int,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        await cart.remove_item(session, user_id, product_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.delete("", status_code=204)
async def clear(user_id: int = Depends(current_user_id), session: AsyncSession = Depends(get_db)):
    await cart.clear(session, user_id)
