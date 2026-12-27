from typing import Any

from redis.asyncio import Redis

from config import settings

redis_client: Redis | None = None


async def init_redis() -> None:
    global redis_client
    redis_url: str | Any = getattr(settings, "REDIS_URL", "redis://redis:6379/0")
    redis_client = Redis.from_url(
        url=redis_url,
        encoding="utf-8",
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
    )


async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None


async def get_redis() -> Redis:
    if redis_client is None:
        raise RuntimeError("Redis client is not initialized")
    return redis_client
