from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.engine import get_db

bearer = HTTPBearer()


async def current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
) -> int:
    try:
        return decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc


async def db_session(session: AsyncSession = Depends(get_db)):
    return session


def client_ip(request: Request) -> str:
    return request.headers.get("X-Real-IP") or request.client.host
