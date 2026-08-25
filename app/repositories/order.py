from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.order import Order


async def get(session: AsyncSession, order_id: int):
    return await session.get(Order, order_id)


async def list_for_user(session: AsyncSession, user_id: int):
    result = await session.execute(
        select(Order).where(Order.user_id == user_id).order_by(Order.id.desc())
    )
    return list(result.scalars().all())


async def add(session: AsyncSession, order: Order):
    session.add(order)
    await session.flush()
    return order
