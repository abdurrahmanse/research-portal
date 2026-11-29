"""What every step of the seed shares."""

import random
import uuid
from datetime import UTC, date, datetime, time
from pathlib import Path
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.seed.data.names import FIRST, LAST


def at(day: date, hour: int = 10) -> datetime:
    return datetime.combine(day, time(hour), tzinfo=UTC)


class SeedBuilder:
    def __init__(self, db: AsyncSession, settings: Settings) -> None:
        self.db = db
        self.root = Path(settings.storage_dir)
        # One generator, used in a fixed order, makes the demo data repeatable.
        self.rng = random.Random(2026)  # noqa: S311
        self.today = date.today()
        self.counts: dict[str, int] = {}
        self.student_serial = 0

    def add(self, item: Any) -> Any:
        if getattr(item, "id", None) is None:
            item.id = uuid.uuid4()
        self.db.add(item)
        self.count(type(item).__name__)
        return item

    def count(self, name: str) -> None:
        self.counts[name] = self.counts.get(name, 0) + 1

    def person(self) -> str:
        return f"{self.rng.choice(FIRST)} {self.rng.choice(LAST)}"
