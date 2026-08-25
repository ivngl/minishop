from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.retry import retry_on_serialization_failure
from app.exceptions import NotFoundError
from app.models.cart import Cart, CartItem
from app.models.product import Product


async def get_or_create_cart(session: AsyncSession, user_id: int):
    result = await session.execute(
        select(Cart).options(selectinload(Cart.items)).where(Cart.user_id == user_id)
    )
    cart = result.scalar_one_or_none()

    if cart is None:
        cart = Cart(user_id=user_id)
        session.add(cart)
        try:
            await session.flush()
            await session.commit()
        except IntegrityError:
            await session.rollback()
            result = await session.execute(
                select(Cart).options(selectinload(Cart.items)).where(Cart.user_id == user_id)
            )
            cart = result.scalar_one()
        else:
            await session.refresh(cart)

    return cart


@retry_on_serialization_failure
async def add_item(session: AsyncSession, user_id: int, product_id: int, qty: int):
    cart = await get_or_create_cart(session, user_id)
    product = await session.get(Product, product_id)

    if product is None:
        raise NotFoundError("Product not found")

    result = await session.execute(
        select(CartItem)
        .where(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        .with_for_update()
    )
    item = result.scalar_one_or_none()

    if item:
        await session.execute(
            update(CartItem)
            .where(CartItem.id == item.id)
            .values(qty=CartItem.qty + qty)
        )
    else:
        item = CartItem(cart_id=cart.id, product_id=product_id, qty=qty)
        session.add(item)

    await session.commit()
    return await get_or_create_cart(session, user_id)


@retry_on_serialization_failure
async def update_item(session: AsyncSession, user_id: int, product_id: int, qty: int):
    cart = await get_or_create_cart(session, user_id)
    result = await session.execute(
        select(CartItem)
        .where(CartItem.cart_id == cart.id, CartItem.product_id == product_id)
        .with_for_update()
    )
    item = result.scalar_one_or_none()

    if item is None:
        raise NotFoundError("Cart item not found")

    await session.execute(
        update(CartItem)
        .where(CartItem.id == item.id)
        .values(qty=qty)
    )
    await session.commit()
    return await get_or_create_cart(session, user_id)


async def remove_item(session: AsyncSession, user_id: int, product_id: int):
    cart = await get_or_create_cart(session, user_id)
    item = await session.scalar(
        select(CartItem).where(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product_id,
        )
    )
    if item is None:
        raise NotFoundError("Cart item not found")

    await session.delete(item)
    await session.commit()


async def clear(session: AsyncSession, user_id: int):
    cart = await get_or_create_cart(session, user_id)
    for item in list(cart.items):
        await session.delete(item)
    await session.commit()
