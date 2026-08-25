from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import current_user_id
from app.db.engine import get_db
from app.exceptions import ConflictError, NotFoundError
from app.schemas.order import OrderResponse
from app.services import order

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderResponse, status_code=201)
async def create(
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await order.create_from_cart(session, user_id)
    except ConflictError as exc:
        raise HTTPException(409, str(exc))


@router.get("", response_model=list[OrderResponse])
async def list_orders(
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    return await order.list_for_user(session, user_id)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await order.get(session, user_id, order_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.post("/{order_id}/cancel", response_model=OrderResponse)
async def cancel(
    order_id: int,
    user_id: int = Depends(current_user_id),
    session: AsyncSession = Depends(get_db),
):
    try:
        return await order.cancel(session, user_id, order_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))
    except ConflictError as exc:
        raise HTTPException(409, str(exc))
