"""Recreates the end-to-end database and clears its Redis database."""

import asyncio
import os

import asyncpg
from redis.asyncio import Redis


async def main() -> None:
    url = os.environ["DATABASE_URL"].replace("+asyncpg", "")
    server, name = url.rsplit("/", 1)
    if not name.endswith("_e2e"):
        raise SystemExit("Refusing to drop a database whose name lacks `_e2e`")
    connection = await asyncpg.connect(f"{server}/postgres")
    try:
        await connection.execute(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)')
        await connection.execute(f'CREATE DATABASE "{name}"')
    finally:
        await connection.close()
    redis = Redis.from_url(os.environ["REDIS_URL"])
    keys = [key async for key in redis.scan_iter(f"{os.environ['REDIS_PREFIX']}:*")]
    if keys:
        await redis.delete(*keys)
    await redis.aclose()


asyncio.run(main())
