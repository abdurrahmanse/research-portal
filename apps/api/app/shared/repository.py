"""Base class for module repositories, the only layer that runs queries."""

from sqlalchemy.ext.asyncio import AsyncSession


class BaseRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
