from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.product import Product


async def get(session: AsyncSession, product_id: int):
    return await session.get(Product, product_id)


async def list_all(session: AsyncSession):
    result = await session.execute(select(Product).order_by(Product.id))
    return list(result.scalars().all())


async def add(session: AsyncSession, product: Product):
    session.add(product)
    await session.flush()
    return product
