from redis.asyncio import Redis

from app.core.errors import AppError

# Increment and set the expiry in one atomic step.
_INCREMENT = """
local count = redis.call('INCR', KEYS[1])
if count == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end
return {count, redis.call('TTL', KEYS[1])}
"""


async def hit(redis: Redis, key: str, window_seconds: int) -> tuple[int, int]:
    count, ttl = await redis.eval(_INCREMENT, 1, key, window_seconds)
    return int(count), max(int(ttl), 1)


def too_many_requests(retry_after: int) -> AppError:
    return AppError(
        429,
        "RATE_LIMITED",
        "Too many attempts. Please wait and try again.",
        headers={"Retry-After": str(retry_after)},
    )


async def enforce(redis: Redis, key: str, limit: int, window_seconds: int) -> None:
    count, retry_after = await hit(redis, key, window_seconds)
    if count > limit:
        raise too_many_requests(retry_after)
