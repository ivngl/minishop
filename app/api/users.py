from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import current_user_id
from app.db.engine import get_db
from app.exceptions import NotFoundError
from app.schemas.user import UserResponse, UserUpdate
from app.services.user import delete_user, get_me, update_me

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserResponse)
async def me(user_id: int = Depends(current_user_id), session: AsyncSession = Depends(get_db)):
    try:
        return await get_me(session, user_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.patch("/me", response_model=UserResponse)
async def update(
    data: UserUpdate,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await update_me(session, user_id, data.email)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    session: AsyncSession = Depends(get_db),
):
    try:
        return await get_me(session, user_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.delete("/{user_id}", status_code=204)
async def delete(
    user_id: int,
    session: AsyncSession = Depends(get_db),
):
    try:
        await delete_user(session, user_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))
