from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


async def get_by_id(session: AsyncSession, user_id: int):
    return await session.get(User, user_id)


async def get_by_email(session: AsyncSession, email: str):
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def add(session: AsyncSession, user: User):
    session.add(user)
    await session.flush()
    return user
