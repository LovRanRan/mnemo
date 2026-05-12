import json
from typing import Any

from redis.asyncio import Redis

from app.config import settings

redis_client: Redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)


async def cache_get_json(key: str) -> Any | None:
    cached = await redis_client.get(key)
    if cached is None:
        return None
    return json.loads(cached)


async def cache_set_json(
    key: str,
    value: Any,
    ttl_seconds: int | None = None,
) -> None:
    ttl = ttl_seconds if ttl_seconds is not None else settings.CACHE_TTL_SECONDS
    payload = json.dumps(value)
    await redis_client.set(key, payload, ex=ttl)


async def cache_delete_pattern(pattern: str) -> None:
    async for key in redis_client.scan_iter(match=pattern):
        await redis_client.delete(key)
