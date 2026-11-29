"""What other modules may use."""

import uuid

from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.publications.repository import PublicationRepository


async def published_count(db: AsyncSession, project_ids: Select[uuid.UUID]) -> int:
    return await PublicationRepository(db).count_published(project_ids)


__all__ = ["published_count"]
