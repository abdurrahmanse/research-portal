"""Small helpers shared by feature modules."""

import uuid
from collections.abc import Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import DateTime, Select, func, select, tuple_
from sqlalchemy import Sequence as DatabaseSequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Mapped, mapped_column

from app.core.errors import AppError
from app.shared.pagination import decode_cursor, encode_cursor


class Record:
    """Primary key and creation time for every feature table."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


def one_of(column: str, values: Sequence[str]) -> str:
    return f"{column} IN ({', '.join(repr(str(value)) for value in values)})"


async def get_or_404[T](db: AsyncSession, model: type[T], item_id: uuid.UUID) -> T:
    item = await db.get(model, item_id)
    if item is None:
        raise not_found()
    return item


async def paginate(
    db: AsyncSession, query: Select[Any], model: Any, cursor: str | None, limit: int
) -> tuple[list[Any], str | None]:
    """Newest first, keyset on (created_at, id)."""
    if cursor:
        query = query.where(tuple_(model.created_at, model.id) < decode_cursor(cursor))
    query = query.order_by(model.created_at.desc(), model.id.desc()).limit(limit + 1)
    rows = list((await db.scalars(query)).all())
    if len(rows) <= limit:
        return rows, None
    last = rows[limit - 1]
    return rows[:limit], encode_cursor(last.created_at, last.id)


async def next_number(db: AsyncSession, sequence: DatabaseSequence) -> int:
    """A number no other request can receive. Gaps are possible and harmless."""
    return int(await db.scalar(select(sequence.next_value())) or 0)


def not_found() -> AppError:
    return AppError(404, "NOT_FOUND", "The record was not found.")


def conflict(message: str) -> AppError:
    return AppError(409, "CONFLICT", message)


def forbidden() -> AppError:
    return AppError(403, "FORBIDDEN", "You do not have access to this.")
