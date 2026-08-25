from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password
from app.exceptions import ConflictError, UnauthorizedError
from app.models.user import User, UserRole
from app.repositories import user as users


async def register(session: AsyncSession, email: str, password: str) -> User:
    if await users.get_by_email(session, email):
        raise ConflictError("Email already registered")

    user = User(
        email=email,
        hashed_password=hash_password(password),
        role=UserRole.USER,
    )
    await users.add(session, user)
    await session.commit()
    await session.refresh(user)
    return user


async def login(session: AsyncSession, email: str, password: str) -> str:
    user = await users.get_by_email(session, email)

    if user is None or not verify_password(password, user.hashed_password):
        raise UnauthorizedError("Invalid email or password")

    return create_access_token(user.id)
