"""Delivers queued email. Run with `python -m app.worker`."""

import asyncio
import contextlib

import httpx
import structlog
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.infrastructure.email import build_email_sender
from app.infrastructure.outbox import deliver_next

IDLE_SECONDS = 1.0
ERROR_SECONDS = 5.0
logger = structlog.get_logger(__name__)


async def run() -> None:
    settings = get_settings()
    configure_logging(json_output=settings.is_production)
    engine = create_async_engine(settings.database_url, pool_pre_ping=True)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    secret = settings.secret_key.get_secret_value()
    logger.info("email_worker_started", driver=settings.email_driver)
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            sender = build_email_sender(settings, client)
            while True:
                try:
                    busy = await deliver_next(sessions, sender, secret)
                except (SQLAlchemyError, OSError):
                    logger.exception("email_worker_error")
                    await asyncio.sleep(ERROR_SECONDS)
                    continue
                if not busy:
                    await asyncio.sleep(IDLE_SECONDS)
    finally:
        await engine.dispose()


def main() -> None:
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(run())


if __name__ == "__main__":
    main()
