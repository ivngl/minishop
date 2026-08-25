from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import client_ip
from app.db.engine import get_db
from app.exceptions import ConflictError, UnauthorizedError
from app.redis.rate_limit import allow
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth import login, register

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register_route(data: RegisterRequest, session: AsyncSession = Depends(get_db)):
    try:
        return await register(session, data.email, data.password)
    except ConflictError as exc:
        raise HTTPException(409, str(exc))


@router.post("/login", response_model=TokenResponse)
async def login_route(
    data: LoginRequest,
    request: Request,
    session: AsyncSession = Depends(get_db),
):
    key = f"login:{client_ip(request)}"
    if not await allow(request.app.state.redis, key, limit=10, window=60):
        raise HTTPException(429, "Too many login attempts")

    try:
        token = await login(session, data.email, data.password)
        return {"access_token": token, "token_type": "bearer"}
    except UnauthorizedError as exc:
        raise HTTPException(401, str(exc))


@router.post("/refresh", response_model=TokenResponse)
async def refresh_not_implemented():
    raise HTTPException(501, "Refresh token flow is intentionally left for the next lesson")
