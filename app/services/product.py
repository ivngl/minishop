from decimal import Decimal
from sqlalchemy.orm.exc import StaleDataError
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ConflictError, NotFoundError
from app.models.product import Product
from app.repositories import product as products


async def create(session: AsyncSession, name: str, description: str, price: Decimal, stock: int):
    product = Product(name=name, description=description, price=price, stock=stock)
    await products.add(session, product)
    await session.commit()
    await session.refresh(product)
    return product


async def get(session: AsyncSession, product_id: int):
    product = await products.get(session, product_id)
    if product is None:
        raise NotFoundError("Product not found")
    return product


async def list_all(session: AsyncSession):
    return await products.list_all(session)


async def update(session: AsyncSession, product_id: int, **values):
    product = await get(session, product_id)
    for key, value in values.items():
        if value is not None:
            setattr(product, key, value)
    try:
        await session.commit()
    except StaleDataError as exc:
        await session.rollback()
        raise ConflictError("Product was modified by another request") from exc
    await session.refresh(product)
    return product


async def delete(session: AsyncSession, product_id: int):
    product = await get(session, product_id)
    await session.delete(product)
    await session.commit()
