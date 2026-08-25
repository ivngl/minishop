from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import NotFoundError
from app.repositories import user as users


async def get_me(session: AsyncSession, user_id: int):
    user = await users.get_by_id(session, user_id)
    if user is None:
        raise NotFoundError("User not found")
    return user


async def update_me(session: AsyncSession, user_id: int, email: str | None):
    user = await get_me(session, user_id)

    if email is not None:
        user.email = email

    await session.commit()
    await session.refresh(user)
    return user


async def delete_user(session: AsyncSession, user_id: int):
    user = await get_me(session, user_id)
    await session.delete(user)
    await session.commit()
