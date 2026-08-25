from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import ConflictError, NotFoundError
from app.models.cart import Cart, CartItem
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.repositories import order as orders


async def create_from_cart(session: AsyncSession, user_id: int):
    result = await session.execute(
        select(Cart)
        .options(selectinload(Cart.items).selectinload(CartItem.product))
        .where(Cart.user_id == user_id)
    )
    cart = result.scalar_one_or_none()

    if cart is None or not cart.items:
        raise ConflictError("Cart is empty")

    total = Decimal("0")
    order = Order(user_id=user_id, total_price=Decimal("0"), status=OrderStatus.PENDING)

    for item in cart.items:
        if item.qty > item.product.stock:
            raise ConflictError(f"Not enough stock for product {item.product.id}")

        item.product.stock -= item.qty
        line_price = item.product.price
        total += line_price * item.qty

        order.items.append(
            OrderItem(
                product_id=item.product.id,
                qty=item.qty,
                price=line_price,
            )
        )

    order.total_price = total
    session.add(order)

    for item in list(cart.items):
        await session.delete(item)

    await session.commit()
    await session.refresh(order)
    return order


async def get(session: AsyncSession, user_id: int, order_id: int):
    order = await orders.get(session, order_id)
    if order is None or order.user_id != user_id:
        raise NotFoundError("Order not found")
    return order


async def list_for_user(session: AsyncSession, user_id: int):
    return await orders.list_for_user(session, user_id)


async def cancel(session: AsyncSession, user_id: int, order_id: int):
    order = await get(session, user_id, order_id)

    if order.status not in {OrderStatus.PENDING}:
        raise ConflictError("Only pending orders can be canceled")

    order.status = OrderStatus.CANCELLED
    await session.commit()
    await session.refresh(order)
    return order
