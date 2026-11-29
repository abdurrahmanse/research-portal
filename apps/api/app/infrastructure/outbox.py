"""Durable email delivery.

A message is stored in the same transaction as the change that caused it, then a
worker delivers it with retries. Bodies can contain one-time codes, so they are
encrypted at rest and erased once the message reaches a final state. Delivery is
at least once: a crash after sending can repeat a message.
"""

import json
import uuid
from dataclasses import asdict
from datetime import UTC, datetime, timedelta
from enum import StrEnum

import httpx
import structlog
from cryptography.fernet import InvalidToken
from sqlalchemy import DateTime, Index, String, Text, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from sqlalchemy.orm import Mapped, mapped_column

from app.core.security import payload_cipher
from app.infrastructure.database import Base
from app.infrastructure.email import EmailMessage, EmailSender

MAX_ATTEMPTS = 5
FIRST_RETRY = timedelta(seconds=5)
logger = structlog.get_logger(__name__)


class OutboxStatus(StrEnum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"
    EXPIRED = "EXPIRED"


class OutboxMessage(Base):
    __tablename__ = "email_outbox"
    __table_args__ = (
        Index(
            "ix_email_outbox_due",
            "next_attempt_at",
            postgresql_where=text("status = 'PENDING'"),
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    status: Mapped[str] = mapped_column(String(16), default=OutboxStatus.PENDING)
    payload: Mapped[str | None] = mapped_column(Text)
    # Kept for the delivery status view. Subjects never contain codes.
    recipient: Mapped[str | None] = mapped_column(String(320))
    subject: Mapped[str | None] = mapped_column(String(200))
    attempts: Mapped[int] = mapped_column(default=0)
    next_attempt_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[str | None] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


def enqueue(
    db: AsyncSession,
    secret: str,
    message: EmailMessage,
    *,
    ttl: timedelta | None = None,
) -> None:
    """Adds to the caller's transaction; the caller commits."""
    body = json.dumps(asdict(message)).encode()
    db.add(
        OutboxMessage(
            payload=payload_cipher(secret).encrypt(body).decode(),
            recipient=message.to,
            subject=message.subject[:200],
            expires_at=datetime.now(UTC) + ttl if ttl else None,
        )
    )


def _finish(item: OutboxMessage, status: OutboxStatus, error: str | None) -> None:
    item.status = status
    item.last_error = error
    item.payload = None


def _is_permanent(error: Exception) -> bool:
    if not isinstance(error, httpx.HTTPStatusError):
        return False
    code = error.response.status_code
    return 400 <= code < 500 and code != 429


def _describe(error: Exception) -> str:
    # Never store provider response bodies: they can repeat message content.
    if isinstance(error, httpx.HTTPStatusError):
        return f"HTTP {error.response.status_code}"
    return type(error).__name__


async def recent(db: AsyncSession, limit: int) -> list[OutboxMessage]:
    query = select(OutboxMessage).order_by(OutboxMessage.created_at.desc())
    return list(await db.scalars(query.limit(limit)))


async def deliver_next(
    sessions: async_sessionmaker[AsyncSession], sender: EmailSender, secret: str
) -> bool:
    """Handles one due message. Returns False when nothing is due."""
    async with sessions() as db:
        # SKIP LOCKED lets several workers run without sending the same row.
        item = await db.scalar(
            select(OutboxMessage)
            .where(
                OutboxMessage.status == OutboxStatus.PENDING,
                OutboxMessage.next_attempt_at <= func.now(),
            )
            .order_by(OutboxMessage.next_attempt_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if item is None:
            return False

        if item.expires_at and item.expires_at <= datetime.now(UTC):
            _finish(item, OutboxStatus.EXPIRED, None)
        else:
            item.attempts += 1
            try:
                raw = payload_cipher(secret).decrypt((item.payload or "").encode())
                await sender.send(EmailMessage(**json.loads(raw)))
            except InvalidToken:
                _finish(item, OutboxStatus.FAILED, "InvalidToken")
            except (httpx.HTTPError, OSError) as error:
                reason = _describe(error)
                logger.warning(
                    "email_delivery_failed", reason=reason, attempt=item.attempts
                )
                if item.attempts >= MAX_ATTEMPTS or _is_permanent(error):
                    _finish(item, OutboxStatus.FAILED, reason)
                else:
                    item.last_error = reason
                    delay = FIRST_RETRY * 2 ** (item.attempts - 1)
                    item.next_attempt_at = datetime.now(UTC) + delay
            else:
                _finish(item, OutboxStatus.SENT, None)
        await db.commit()
        return True
