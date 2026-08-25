import asyncio
import functools
import logging

from sqlalchemy.exc import OperationalError
from sqlalchemy.orm.exc import StaleDataError

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
BASE_DELAY = 0.05


def retry_on_serialization_failure(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        last_exc = None
        for attempt in range(MAX_RETRIES):
            try:
                return await func(*args, **kwargs)
            except (OperationalError, StaleDataError) as exc:
                if not _is_retryable(exc):
                    raise
                last_exc = exc
                if attempt < MAX_RETRIES - 1:
                    delay = BASE_DELAY * (2 ** attempt)
                    logger.warning(
                        "Retryable DB failure on attempt %d/%d, retrying in %.2fs",
                        attempt + 1, MAX_RETRIES, delay,
                    )
                    await asyncio.sleep(delay)
        raise last_exc

    return wrapper


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, StaleDataError):
        return True
    if isinstance(exc, OperationalError):
        msg = str(exc).lower()
        return "could not serialize" in msg or "deadlock detected" in msg
    return False
