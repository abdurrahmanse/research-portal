"""One-time codes in Redis: hashed, expiring, single-use, attempt-limited."""

from enum import StrEnum

from redis.asyncio import Redis

from app.core.security import keyed_hash, new_numeric_code
from app.infrastructure import rate_limit
from app.modules.authentication import policies


class Purpose(StrEnum):
    REGISTRATION = "registration"
    LOGIN = "login"
    PASSWORD_RESET = "password-reset"  # noqa: S105


# Compare, count and consume atomically, so parallel guesses cannot slip through.
_CHECK = """
local stored = redis.call('HGET', KEYS[1], 'hash')
if not stored then return 0 end
if stored == ARGV[1] then
  redis.call('DEL', KEYS[1])
  return 1
end
if redis.call('HINCRBY', KEYS[1], 'attempts', 1) >= tonumber(ARGV[2]) then
  redis.call('DEL', KEYS[1])
end
return 0
"""


class CodeStore:
    def __init__(self, redis: Redis, prefix: str, secret: str) -> None:
        self._redis = redis
        self._prefix = prefix
        self._secret = secret

    def _key(self, purpose: Purpose, subject: str) -> str:
        return f"{self._prefix}:code:{purpose}:{keyed_hash(self._secret, subject)}"

    def _digest(self, purpose: Purpose, subject: str, code: str) -> str:
        return keyed_hash(self._secret, purpose, subject, code)

    async def issue(self, purpose: Purpose, subject: str, email: str) -> str | None:
        """Replaces any earlier code. Returns None inside the resend cooldown or
        once the send cap is reached."""
        key = self._key(purpose, subject)
        first = await self._redis.set(
            f"{key}:cooldown", "1", nx=True, ex=policies.CODE_RESEND_COOLDOWN
        )
        if not first:
            return None
        count, _ = await rate_limit.hit(
            self._redis,
            f"{self._prefix}:code-sends:{keyed_hash(self._secret, email)}",
            int(policies.CODE_SEND_WINDOW.total_seconds()),
        )
        if count > policies.CODE_SEND_LIMIT:
            return None
        code = new_numeric_code(policies.CODE_LENGTH)
        async with self._redis.pipeline(transaction=True) as pipe:
            pipe.delete(key)
            pipe.hset(key, mapping={"hash": self._digest(purpose, subject, code)})
            pipe.expire(key, policies.CODE_TTL)
            await pipe.execute()
        return code

    async def consume(self, purpose: Purpose, subject: str, code: str) -> bool:
        result = await self._redis.eval(
            _CHECK,
            1,
            self._key(purpose, subject),
            self._digest(purpose, subject, code),
            policies.CODE_MAX_ATTEMPTS,
        )
        return bool(result)
