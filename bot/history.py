import json
import redis.asyncio as aioredis

MAX_HISTORY = 20  # overridable via config


class HistoryManager:
    def __init__(self, redis_url: str, max_history: int = MAX_HISTORY):
        self._redis = aioredis.from_url(redis_url, decode_responses=True)
        self._max = max_history

    def _key(self, user_id: int) -> str:
        return f"history:{user_id}"

    async def get(self, user_id: int) -> list[dict]:
        raw = await self._redis.get(self._key(user_id))
        return json.loads(raw) if raw else []

    async def append(self, user_id: int, role: str, content: str) -> None:
        messages = await self.get(user_id)
        messages.append({"role": role, "content": content})
        if len(messages) > self._max:
            # keep pairs: drop oldest user+assistant pair
            messages = messages[2:]
        await self._redis.set(self._key(user_id), json.dumps(messages))

    async def clear(self, user_id: int) -> None:
        await self._redis.delete(self._key(user_id))

    async def close(self) -> None:
        await self._redis.aclose()
