from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from fastapi import Request, Response, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.cache import redis_client
from app.config import settings


@dataclass(frozen=True)
class RateLimitExceeded(Exception):
    retry_after_seconds: int


async def check_rate_limit(
    key: str,
    limit: int,
    window_seconds: int,
) -> None:
    current = await redis_client.incr(key)
    if current == 1:
        await redis_client.expire(key, window_seconds)

    if current > limit:
        ttl = await redis_client.ttl(key)
        retry_after = ttl if ttl > 0 else window_seconds
        raise RateLimitExceeded(retry_after_seconds=retry_after)


def get_client_ip(request: Request) -> str:
    forwarded_for = request.headers.get("x-forwarded-for")
    if forwarded_for is not None:
        return forwarded_for.split(",")[0].strip()
    if request.client is None:
        return "unknown"
    return request.client.host


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        client_ip = get_client_ip(request)

        try:
            await check_rate_limit(
                key=f"rate:global:ip:{client_ip}",
                limit=settings.GLOBAL_RATE_LIMIT_REQUESTS,
                window_seconds=settings.GLOBAL_RATE_LIMIT_WINDOW_SECONDS,
            )

            if request.url.path == "/auth/login":
                await check_rate_limit(
                    key=f"rate:login:ip:{client_ip}",
                    limit=settings.LOGIN_RATE_LIMIT_REQUESTS,
                    window_seconds=settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS,
                )
        except RateLimitExceeded as err:
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded"},
                headers={"Retry-After": str(err.retry_after_seconds)},
            )

        return await call_next(request)
