from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.engine import get_db
from app.exceptions import ConflictError, NotFoundError
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services import product

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductResponse, status_code=201)
async def create(data: ProductCreate, session: AsyncSession = Depends(get_db)):
    return await product.create(session, **data.model_dump())


@router.get("", response_model=list[ProductResponse])
async def list_all(session: AsyncSession = Depends(get_db)):
    return await product.list_all(session)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_one(product_id: int, session: AsyncSession = Depends(get_db)):
    try:
        return await product.get(session, product_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))


@router.patch("/{product_id}", response_model=ProductResponse)
async def update(
    product_id: int,
    data: ProductUpdate,
    session: AsyncSession = Depends(get_db),
):
    try:
        return await product.update(session, product_id, **data.model_dump(exclude_unset=True))
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))
    except ConflictError as exc:
        raise HTTPException(409, str(exc))


@router.delete("/{product_id}", status_code=204)
async def delete(product_id: int, session: AsyncSession = Depends(get_db)):
    try:
        await product.delete(session, product_id)
    except NotFoundError as exc:
        raise HTTPException(404, str(exc))
