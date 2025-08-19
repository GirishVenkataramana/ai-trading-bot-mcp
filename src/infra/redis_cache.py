from redis import asyncio as aioredis
from src.infra.settings import settings

class RedisClient:
    def __init__(self):
        self._redis: aioredis.Redis | None = None
        self._url = settings.REDIS_URL

    async def connect(self):
        if not self._redis:
            self._redis = aioredis.from_url(
                self._url,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self._redis.ping()
        return self._redis

    @property
    def redis(self) -> aioredis.Redis:
        if not self._redis:
            raise RuntimeError("Redis not connected")
        return self._redis

    async def close(self):
        if self._redis:
            await self._redis.aclose()
            self._redis = None

redis_client = RedisClient()
