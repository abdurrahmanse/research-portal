"""Keyset pagination over (created_at, id), newest first."""

import base64
import uuid
from datetime import datetime

from app.core.errors import AppError


def encode_cursor(created_at: datetime, item_id: uuid.UUID) -> str:
    raw = f"{created_at.isoformat()}|{item_id}"
    return base64.urlsafe_b64encode(raw.encode()).decode()


def decode_cursor(cursor: str) -> tuple[datetime, uuid.UUID]:
    try:
        created, item_id = base64.urlsafe_b64decode(cursor).decode().split("|")
        return datetime.fromisoformat(created), uuid.UUID(item_id)
    except ValueError as error:
        raise AppError(422, "INVALID_CURSOR", "The page cursor is invalid.") from error
