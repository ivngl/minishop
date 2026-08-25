from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.cart import Cart, CartItem


async def get_cart(session: AsyncSession, user_id: int):
    result = await session.execute(select(Cart).where(Cart.user_id == user_id))
    return result.scalar_one_or_none()


async def get_item(session: AsyncSession, cart_id: int, product_id: int):
    result = await session.execute(
        select(CartItem).where(
            CartItem.cart_id == cart_id,
            CartItem.product_id == product_id,
        )
    )
    return result.scalar_one_or_none()
